import json
import tempfile
import unittest
from pathlib import Path

from gamelang.compiler import compile_source
from gamelang.diagnostics import GameLangError
from gamelang.interpreter import run
from gamelang.ir import IRProgram


SOURCE = """entity player {
    health = 100;
    x = 0;
    y = 0;
}
entity enemy {
    health = 25;
    x = 0;
    y = 0;
}
repeat 2 { move player by (3, 1); }
when player touches enemy {
    damage player by 7;
    print player.health;
}
"""


class PipelineTests(unittest.TestCase):
    def test_interpreter_state(self):
        result = run(compile_source(SOURCE).ir, [("player", "enemy")])
        self.assertEqual(result.state.entities["player"].properties["health"], 93)
        self.assertEqual(result.state.entities["player"].properties["x"], 6)
        self.assertEqual(result.output, ["93"])

    def test_collision_is_symmetric(self):
        result = run(compile_source(SOURCE).ir, [("enemy", "player")])
        self.assertEqual(result.output, ["93"])

    def test_ir_json_roundtrip(self):
        original = compile_source(SOURCE).ir
        restored = IRProgram.from_dict(json.loads(original.to_json()))
        self.assertEqual(run(original, [("player", "enemy")]).snapshot(), run(restored, [("player", "enemy")]).snapshot())

    def test_generated_python_equivalence(self):
        compilation = compile_source(SOURCE, optimize_ir=True)
        namespace = {"__name__": "generated_test"}
        exec(compile(compilation.python, "generated.py", "exec"), namespace)
        interpreted = run(compilation.ir, [("player", "enemy")]).snapshot()
        generated = namespace["run"]([("player", "enemy")]).snapshot()
        self.assertEqual(interpreted, generated)

    def test_generated_file_is_valid_python(self):
        code = compile_source(SOURCE).python
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            path = Path(directory) / "game.py"
            path.write_text(code, encoding="utf-8")
            compile(path.read_text(encoding="utf-8"), str(path), "exec")

    def test_optimization_preserves_division_error_in_zero_product(self):
        source = "entity p { health = 10; x = 0; y = 0; } print (1 / p.x) * 0;"
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                compilation = compile_source(source, optimize_ir=optimized)
                with self.assertRaises(ZeroDivisionError):
                    run(compilation.ir)
                namespace = {"__name__": "generated_test"}
                exec(compile(compilation.python, "generated.py", "exec"), namespace)
                with self.assertRaises(ZeroDivisionError):
                    namespace["run"]()

    def test_boolean_short_circuit_matches_generated_python(self):
        prefix = "entity p { health = 10; x = 0; y = 0; } "
        for expr, expected in (("false and (1 / p.x > 0)", "false"),
                               ("true or (1 / p.x > 0)", "true")):
            for optimized in (False, True):
                with self.subTest(expr=expr, optimized=optimized):
                    compilation = compile_source(prefix + f"print {expr};", optimize_ir=optimized)
                    namespace = {"__name__": "generated_test"}
                    exec(compile(compilation.python, "generated.py", "exec"), namespace)
                    self.assertEqual(run(compilation.ir).output, [expected])
                    self.assertEqual(namespace["run"]().output, [expected])

    def test_strength_property_drives_damage_in_both_execution_routes(self):
        source = """entity player { health = 100; strength = 20; x = 0; y = 0; }
entity enemy { health = 30; x = 0; y = 0; }
when player touches enemy { damage enemy by player.strength; print enemy.health; }
"""
        compilation = compile_source(source)
        namespace = {"__name__": "generated_test"}
        exec(compile(compilation.python, "generated.py", "exec"), namespace)
        interpreted = run(compilation.ir, [("player", "enemy")])
        generated = namespace["run"]([("player", "enemy")])
        self.assertEqual(interpreted.output, ["10"])
        self.assertEqual(interpreted.snapshot(), generated.snapshot())

    def test_negative_dynamic_damage_is_rejected_at_runtime_in_both_routes(self):
        source = "entity p { health = 10; strength = -2; x = 0; y = 0; } damage p by p.strength;"
        compilation = compile_source(source)
        namespace = {"__name__": "generated_test"}
        exec(compile(compilation.python, "generated.py", "exec"), namespace)
        for execute in (lambda: run(compilation.ir), lambda: namespace["run"]()):
            with self.assertRaises(GameLangError) as context:
                execute()
            self.assertEqual(context.exception.diagnostic.code, "R005")

    def test_negative_dynamic_repeat_is_rejected_at_runtime_in_both_routes(self):
        source = "entity p { health = 5; x = 0; y = 0; } damage p by 6; repeat p.health { print 1; }"
        compilation = compile_source(source)
        namespace = {"__name__": "generated_test"}
        exec(compile(compilation.python, "generated.py", "exec"), namespace)
        for execute in (lambda: run(compilation.ir), lambda: namespace["run"]()):
            with self.assertRaises(GameLangError) as context:
                execute()
            self.assertEqual(context.exception.diagnostic.code, "R004")


if __name__ == "__main__":
    unittest.main()

