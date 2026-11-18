
from dataclasses import dataclass

from hybrid_atpg.circuit.model import Circuit
from hybrid_atpg.faults.fault_model import (
    Fault,
    FaultLocation,
)


@dataclass(frozen=True)
class FaultValidationIssue:
    fault: Fault
    reason: str


@dataclass(frozen=True)
class FaultValidationReport:
    valid_faults: tuple[Fault, ...]
    invalid_faults: tuple[FaultValidationIssue, ...]
    duplicate_faults: tuple[Fault, ...]

    @property
    def is_valid(self) -> bool:
        return not self.invalid_faults


class FaultValidator:
    """Validates fault locations against an internal circuit model."""

    @staticmethod
    def validate(
        circuit: Circuit,
        faults: tuple[Fault, ...] | list[Fault],
    ) -> FaultValidationReport:

        gate_map = {
            gate.output: gate
            for gate in circuit.gates
        }

        valid = []
        invalid = []
        duplicates = []

        seen = set()

        for fault in faults:

            if fault in seen:
                duplicates.append(fault)
                continue

            seen.add(fault)

            gate = gate_map.get(fault.gate_id)

            if gate is None:
                invalid.append(
                    FaultValidationIssue(
                        fault,
                        f"Gate {fault.gate_id!r} does not exist.",
                    )
                )
                continue

            if fault.location == FaultLocation.OUTPUT:
                valid.append(fault)
                continue

            if fault.location == FaultLocation.INPUT:

                if fault.input_index is None:
                    invalid.append(
                        FaultValidationIssue(
                            fault,
                            "Input fault has no input index.",
                        )
                    )
                    continue

                if fault.input_index >= len(gate.inputs):
                    invalid.append(
                        FaultValidationIssue(
                            fault,
                            (
                                f"Input index {fault.input_index} "
                                f"is invalid for gate {fault.gate_id}; "
                                f"gate has {len(gate.inputs)} inputs."
                            ),
                        )
                    )
                    continue

                valid.append(fault)
                continue

            invalid.append(
                FaultValidationIssue(
                    fault,
                    f"Unsupported fault location: {fault.location}.",
                )
            )

        return FaultValidationReport(
            valid_faults=tuple(valid),
            invalid_faults=tuple(invalid),
            duplicate_faults=tuple(duplicates),
        )
