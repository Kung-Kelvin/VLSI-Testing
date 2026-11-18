
from dataclasses import dataclass
from typing import Iterable


SUPPORTED_GATES = {
    "AND", "OR", "NAND", "NOR",
    "NOT", "BUF", "XOR", "XNOR",
    "CONST0", "CONST1",
}


@dataclass(frozen=True)
class Gate:
    op: str
    output: str
    inputs: tuple[str, ...]

    def __post_init__(self):
        object.__setattr__(self, "op", self.op.upper())
        object.__setattr__(self, "inputs", tuple(self.inputs))

        if self.op not in SUPPORTED_GATES:
            raise ValueError(f"Unsupported gate: {self.op}")

        if not self.output:
            raise ValueError("Gate output cannot be empty.")

        if self.op in {"NOT", "BUF"} and len(self.inputs) != 1:
            raise ValueError(f"{self.op} requires exactly one input.")

        if self.op in {"XOR", "XNOR"} and len(self.inputs) != 2:
            raise ValueError(f"{self.op} requires exactly two inputs.")

        if self.op in {"AND", "OR", "NAND", "NOR"} and len(self.inputs) < 2:
            raise ValueError(f"{self.op} requires at least two inputs.")

        if self.op in {"CONST0", "CONST1"} and self.inputs:
            raise ValueError(f"{self.op} cannot have inputs.")


@dataclass(frozen=True)
class Circuit:
    primary_inputs: tuple[str, ...]
    gates: tuple[Gate, ...]
    primary_outputs: tuple[str, ...]

    def __post_init__(self):
        object.__setattr__(self, "primary_inputs", tuple(self.primary_inputs))
        object.__setattr__(self, "gates", tuple(self.gates))
        object.__setattr__(self, "primary_outputs", tuple(self.primary_outputs))

        if not self.primary_inputs:
            raise ValueError("Circuit must have at least one primary input.")

        if not self.primary_outputs:
            raise ValueError("Circuit must have at least one primary output.")

        if len(set(self.primary_inputs)) != len(self.primary_inputs):
            raise ValueError("Duplicate primary input.")

        if len(set(self.primary_outputs)) != len(self.primary_outputs):
            raise ValueError("Duplicate primary output.")

        available = set(self.primary_inputs)

        for gate in self.gates:
            if gate.output in available:
                raise ValueError(f"Signal has multiple drivers: {gate.output}")

            missing = set(gate.inputs) - available
            if missing:
                raise ValueError(
                    f"Gate {gate.output} references unavailable signals: "
                    f"{sorted(missing)}. Gates must be topologically ordered."
                )

            available.add(gate.output)

        missing_outputs = set(self.primary_outputs) - available
        if missing_outputs:
            raise ValueError(
                f"Undefined primary outputs: {sorted(missing_outputs)}"
            )
