
from dataclasses import dataclass
from enum import Enum


class FaultType(Enum):
    SA0 = 0
    SA1 = 1


class FaultLocation(Enum):
    OUTPUT = "o"
    INPUT = "i"


@dataclass(frozen=True)
class Fault:
    fault_type: FaultType
    gate_id: str
    location: FaultLocation
    input_index: int | None = None

    def __post_init__(self):
        if not self.gate_id:
            raise ValueError("Fault gate ID cannot be empty.")

        if self.location == FaultLocation.OUTPUT:
            if self.input_index is not None:
                raise ValueError(
                    "Output faults cannot have an input index."
                )

        elif self.location == FaultLocation.INPUT:
            if self.input_index is None or self.input_index < 0:
                raise ValueError(
                    "Input faults require a non-negative input index."
                )

        else:
            raise ValueError(
                f"Unsupported fault location: {self.location}"
            )
    @property
    def site(self):
        if self.location == FaultLocation.OUTPUT:
            return f"{self.gate_id}/o"

        return f"{self.gate_id}/i{self.input_index}"
