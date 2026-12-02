import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from gamelang.cli import main


class CliTests(unittest.TestCase):
    def test_check_valid_file(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            path = Path(directory) / "ok.gl"
            path.write_text("entity p { health = 1; x = 0; y = 0; }", encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(["check", str(path)])
            self.assertEqual(code, 0)
            self.assertIn("OK", out.getvalue())

    def test_invalid_file_prints_line_and_column(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            path = Path(directory) / "bad.gl"
            path.write_text("\nprint @;", encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = main(["check", str(path)])
            self.assertEqual(code, 1)
            self.assertIn(":2:7:", err.getvalue())

    def test_run_can_show_labeled_final_state(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            path = Path(directory) / "arena.gl"
            path.write_text(
                'entity p { health = 10; x = 0; y = 0; } print "inicio"; damage p by 3;',
                encoding="utf-8",
            )
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(["run", str(path), "--show-state"])
            self.assertEqual(code, 0)
            self.assertIn("inicio", out.getvalue())
            self.assertIn("Estado final:", out.getvalue())
            self.assertIn("p: health=7, x=0, y=0", out.getvalue())

    def test_unknown_touch_entity_is_not_silently_ignored(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            path = Path(directory) / "arena.gl"
            path.write_text("entity p { health = 10; x = 0; y = 0; }", encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = main(["run", str(path), "--touch", "p,ghost"])
            self.assertEqual(code, 1)
            self.assertIn("R001", err.getvalue())
            self.assertIn("ghost", err.getvalue())


if __name__ == "__main__":
    unittest.main()

