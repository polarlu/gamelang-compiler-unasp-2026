"""Reproducible, hand-labeled semantic diagnostic study for the article."""
from __future__ import annotations

import json
from pathlib import Path

from gamelang.compiler import compile_source
from gamelang.diagnostics import GameLangError

BASE = "entity p { health = 10; x = 0; y = 0; }\n"

# Each case is a complete syntactically valid program with one intended defect.
ERRORS = [
    ("entidade_duplicada", "S001", BASE + "entity p { health = 2; }"),
    ("propriedade_duplicada", "S002", "entity p { health = 1; health = 2; }"),
    ("inicial_texto", "S003", 'entity p { health = "dez"; }'),
    ("inicial_booleano", "S003", "entity p { health = true; }"),
    ("inicial_dependente", "S004", "entity p { health = 10; x = p.health; }"),
    ("dano_entidade_ausente", "S005", BASE + "damage ghost by 1;"),
    ("evento_entidade_ausente", "S005", BASE + "when p touches ghost { print 1; }"),
    ("referencia_propriedade_ausente", "S006", BASE + "print p.mana;"),
    ("dano_sem_vida", "S006", "entity p { x = 0; y = 0; } damage p by 1;"),
    ("cura_sem_vida", "S006", "entity p { x = 0; y = 0; } heal p by 1;"),
    ("movimento_sem_x", "S006", "entity p { health = 1; y = 0; } move p by (1, 1);"),
    ("movimento_sem_y", "S006", "entity p { health = 1; x = 0; } move p by (1, 1);"),
    ("dano_texto", "S011", BASE + 'damage p by "dois";'),
    ("cura_booleano", "S011", BASE + "heal p by true;"),
    ("movimento_numero", "S012", BASE + "move p by 2;"),
    ("movimento_booleano", "S012", BASE + "move p by false;"),
    ("posicao_x_texto", "S020", BASE + 'move p by ("a", 1);'),
    ("posicao_y_booleano", "S020", BASE + "move p by (1, true);"),
    ("repeticao_real", "S013", BASE + "repeat 2.5 { print 1; }"),
    ("repeticao_texto", "S013", BASE + 'repeat "dois" { print 1; }'),
    ("repeticao_negativa", "S014", BASE + "repeat -1 { print 1; }"),
    ("menos_texto", "S021", BASE + 'print -"um";'),
    ("not_numero", "S021", BASE + "print not 1;"),
    ("soma_booleano_numero", "S022", BASE + "print true + 1;"),
    ("comparacao_texto_numero", "S022", BASE + 'print "a" < 1;'),
    ("conjuncao_numero_booleano", "S022", BASE + "print 1 and true;"),
]

CONTROLS = [
    ("dano_valido", BASE + "damage p by 1;"),
    ("cura_valida", BASE + "heal p by 2;"),
    ("movimento_valido", BASE + "move p by (1, -2);"),
    ("repeticao_valida", BASE + "repeat 2 { print p.health; }"),
    ("evento_valido", BASE + "entity q { health = 2; } when p touches q { damage p by 1; }"),
    ("precedencia_valida", BASE + "print 2 + 3 * 4;"),
    ("booleano_valido", BASE + "print true or false and false;"),
    ("escopo_valido", BASE + "entity q { health = 2; x = 0; y = 0; } print q.health;"),
]


def evaluate():
    rows = []
    for name, expected, source in ERRORS:
        try:
            compile_source(source)
            observed = "ACEITO"
            position = None
        except GameLangError as error:
            d = error.diagnostic
            observed = d.code if d.phase == "semantico" else f"{d.phase}:{d.code}"
            position = [d.span.line, d.span.column]
        rows.append({"case": name, "kind": "error", "expected": expected,
                     "observed": observed, "position": position,
                     "detected": observed == expected and position is not None and min(position) >= 1})
    for name, source in CONTROLS:
        try:
            compile_source(source)
            observed = "ACEITO"
        except GameLangError as error:
            observed = f"{error.diagnostic.phase}:{error.diagnostic.code}"
        rows.append({"case": name, "kind": "control", "expected": "ACEITO",
                     "observed": observed, "false_positive": observed != "ACEITO"})
    summary = {"errors": len(ERRORS),
               "detected": sum(x.get("detected", False) for x in rows),
               "escaped_or_wrong_code": sum(not x.get("detected", False) for x in rows if x["kind"] == "error"),
               "controls": len(CONTROLS),
               "false_positives": sum(x.get("false_positive", False) for x in rows)}
    return {"summary": summary, "cases": rows}


if __name__ == "__main__":
    result = evaluate()
    path = Path(__file__).with_name("semantic_results.json")
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False))
    print(f"Detalhes: {path}")
    if result["summary"]["escaped_or_wrong_code"] or result["summary"]["false_positives"]:
        raise SystemExit(1)
