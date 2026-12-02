from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from .diagnostics import fail
from .source import SourceSpan, UNKNOWN_SPAN


Number = int | float


@dataclass(slots=True)
class EntityState:
    name: str
    properties: dict[str, Number]


@dataclass(slots=True)
class ExecutionResult:
    state: "GameState"
    output: list[str]

    def snapshot(self) -> dict[str, object]:
        return {
            "entities": {
                name: dict(sorted(entity.properties.items()))
                for name, entity in sorted(self.state.entities.items())
            },
            "output": list(self.output),
        }

    def describe(self) -> list[str]:
        """Return a compact, human-readable view of the final game state."""
        lines = ["Estado final:"]
        for name, entity in sorted(self.state.entities.items()):
            properties = ", ".join(
                f"{key}={format_value(value)}"
                for key, value in sorted(entity.properties.items())
            )
            lines.append(f"  {name}: {properties}")
        return lines


@dataclass(slots=True)
class GameState:
    entities: dict[str, EntityState] = field(default_factory=dict)
    output: list[str] = field(default_factory=list)
    events: list[tuple[str, str, Callable[["GameState"], None]]] = field(default_factory=list)

    def add_entity(self, name: str, properties: dict[str, Number]) -> None:
        self.entities[name] = EntityState(name, dict(properties))

    def add_event(self, left: str, right: str, handler: Callable[["GameState"], None]) -> None:
        self.events.append((left, right, handler))

    def property(self, qualified_name: str) -> Number:
        entity, prop = qualified_name.split(".", 1)
        return self.entities[entity].properties[prop]

    def damage(self, entity: str, amount: Number, span: SourceSpan = UNKNOWN_SPAN) -> None:
        self._validate_amount(amount, "dano", span)
        self._entity(entity, span).properties["health"] -= amount

    def heal(self, entity: str, amount: Number, span: SourceSpan = UNKNOWN_SPAN) -> None:
        self._validate_amount(amount, "cura", span)
        self._entity(entity, span).properties["health"] += amount

    def move(self, entity: str, delta: tuple[Number, Number], span: SourceSpan = UNKNOWN_SPAN) -> None:
        if not isinstance(delta, tuple) or len(delta) != 2:
            fail("execucao", "R002", "o movimento precisa de um par de coordenadas", span)
        state = self._entity(entity, span)
        state.properties["x"] += delta[0]
        state.properties["y"] += delta[1]

    @staticmethod
    def repeat_count(value: object, span: SourceSpan = UNKNOWN_SPAN) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            fail("execucao", "R003", "a contagem de repeticao precisa ser um inteiro", span)
        if value < 0:
            fail("execucao", "R004", "a contagem de repeticao nao pode ser negativa", span)
        return value

    def emit(self, value: object) -> None:
        self.output.append(format_value(value))

    def touch(self, left: str, right: str) -> None:
        for name in (left, right):
            if name not in self.entities:
                fail("execucao", "R001", f"entidade inexistente no evento de toque: {name}", UNKNOWN_SPAN)
        for expected_left, expected_right, handler in self.events:
            if (expected_left == left and expected_right == right) or (expected_left == right and expected_right == left):
                handler(self)

    def _entity(self, name: str, span: SourceSpan) -> EntityState:
        if name not in self.entities:
            fail("execucao", "R001", f"entidade inexistente: {name}", span)
        return self.entities[name]

    @staticmethod
    def _validate_amount(value: object, action: str, span: SourceSpan) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            fail("execucao", "R002", f"a quantidade de {action} precisa ser numerica", span)
        if value < 0:
            fail("execucao", "R005", f"a quantidade de {action} nao pode ser negativa", span)


def format_value(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    if isinstance(value, tuple) and len(value) == 2:
        return f"({format_value(value[0])}, {format_value(value[1])})"
    return str(value)

