
from dataclasses import dataclass

from pysat.formula import CNF

from hybrid_atpg.circuit.model import Circuit
from hybrid_atpg.faults.fault_model import (
    Fault,
    FaultLocation,
    FaultType,
)
from hybrid_atpg.atpg.cnf_encoder import CNFEncoder


@dataclass
class EncodedFaultCircuit:
    cnf: CNF
    good_signal_vars: dict[str, int]
    faulty_signal_vars: dict[str, int]
    nvars: int


class FaultEncoder:
    """
    Build a SAT model containing good and faulty circuit copies.

    Both copies share primary-input variables.
    Internal signals are represented by separate variables.
    """

    def __init__(self):
        self.circuit_encoder = CNFEncoder()

    def encode(
        self,
        circuit: Circuit,
        fault: Fault,
    ) -> EncodedFaultCircuit:

        gate_map = {
            gate.output: gate
            for gate in circuit.gates
        }

        gate = gate_map.get(fault.gate_id)

        if gate is None:
            raise ValueError(
                f"Fault references unknown gate: {fault.gate_id}"
            )

        stuck_value = {
            FaultType.SA0: False,
            FaultType.SA1: True,
        }.get(fault.fault_type)

        if stuck_value is None:
            raise ValueError(
                f"Unsupported fault type: {fault.fault_type}"
            )

        input_overrides = {}
        forced_outputs = {}

        if fault.location == FaultLocation.OUTPUT:
            forced_outputs[fault.gate_id] = stuck_value

        elif fault.location == FaultLocation.INPUT:
            index = fault.input_index

            if index is None or not 0 <= index < len(gate.inputs):
                raise ValueError(
                    f"Invalid input index {index} for gate "
                    f"{fault.gate_id}, which has "
                    f"{len(gate.inputs)} inputs."
                )

            input_overrides[
                (fault.gate_id, index)
            ] = stuck_value

        else:
            raise ValueError(
                f"Unsupported fault location: {fault.location}"
            )

        # Allocate primary-input variables once.
        # Both circuit copies use these exact same variables.
        next_var = 1

        primary_input_vars = {}

        for signal in circuit.primary_inputs:
            primary_input_vars[signal] = next_var
            next_var += 1

        # Allocate separate internal signal variables.
        good_signal_vars = dict(primary_input_vars)
        faulty_signal_vars = dict(primary_input_vars)

        for gate in circuit.gates:
            good_signal_vars[gate.output] = next_var
            next_var += 1

        for gate in circuit.gates:
            faulty_signal_vars[gate.output] = next_var
            next_var += 1

        cnf = CNF()

        # Encode the fault-free circuit.
        next_var = self.circuit_encoder.encode_into(
            circuit=circuit,
            cnf=cnf,
            signal_vars=good_signal_vars,
            next_var=next_var,
        )

        # Encode the faulty circuit.
        next_var = self.circuit_encoder.encode_into(
            circuit=circuit,
            cnf=cnf,
            signal_vars=faulty_signal_vars,
            next_var=next_var,
            input_overrides=input_overrides,
            forced_outputs=forced_outputs,
        )

        # Add one difference variable per primary output.
        difference_vars = []

        for output in circuit.primary_outputs:
            good_var = good_signal_vars[output]
            faulty_var = faulty_signal_vars[output]

            difference_var = next_var
            next_var += 1

            self._add_xor(
                cnf,
                good_var,
                faulty_var,
                difference_var,
            )

            difference_vars.append(difference_var)

        # At least one primary output must differ.
        cnf.append(difference_vars)

        return EncodedFaultCircuit(
            cnf=cnf,
            good_signal_vars=good_signal_vars,
            faulty_signal_vars=faulty_signal_vars,
            nvars=next_var - 1,
        )

    @staticmethod
    def _add_xor(cnf, a, b, y):
        """Encode y <-> (a XOR b)."""
        cnf.append([a, b, -y])
        cnf.append([a, -b, y])
        cnf.append([-a, b, y])
        cnf.append([-a, -b, -y])
