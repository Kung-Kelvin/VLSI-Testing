
from dataclasses import dataclass

from pysat.formula import CNF

from hybrid_atpg.circuit.model import Circuit


@dataclass
class EncodedCircuit:
    cnf: CNF
    signal_vars: dict[str, int]
    nvars: int

    def signal_var(self, signal: str) -> int:
        try:
            return self.signal_vars[signal]
        except KeyError:
            raise KeyError(
                f"Unknown circuit signal: {signal}"
            ) from None


class CNFEncoder:
    """Translate a combinational circuit into an equivalent CNF formula."""

    def encode(self, circuit: Circuit) -> EncodedCircuit:
        signal_names = (
            list(circuit.primary_inputs)
            + [gate.output for gate in circuit.gates]
        )

        signal_vars = {
            name: index
            for index, name in enumerate(signal_names, start=1)
        }

        cnf = CNF()

        next_var = self.encode_into(
            circuit=circuit,
            cnf=cnf,
            signal_vars=signal_vars,
            next_var=len(signal_vars) + 1,
        )

        return EncodedCircuit(
            cnf=cnf,
            signal_vars=signal_vars,
            nvars=next_var - 1,
        )

    def encode_into(
        self,
        circuit: Circuit,
        cnf: CNF,
        signal_vars: dict[str, int],
        next_var: int,
        input_overrides: dict[tuple[str, int], bool] | None = None,
        forced_outputs: dict[str, bool] | None = None,
    ) -> int:
        """
        Add circuit constraints to an existing CNF.

        input_overrides:
            (gate_output, input_index) -> forced Boolean value

        forced_outputs:
            gate_output -> forced Boolean value

        Returns the next available variable ID.
        """

        input_overrides = input_overrides or {}
        forced_outputs = forced_outputs or {}

        def new_aux():
            nonlocal next_var
            result = next_var
            next_var += 1
            return result

        def add_not(a, y):
            cnf.append([a, y])
            cnf.append([-a, -y])

        def add_buf(a, y):
            cnf.append([-a, y])
            cnf.append([a, -y])

        def add_and(inputs, y):
            for a in inputs:
                cnf.append([-y, a])

            cnf.append([-a for a in inputs] + [y])

        def add_or(inputs, y):
            for a in inputs:
                cnf.append([-a, y])

            cnf.append([*inputs, -y])

        def add_xor(a, b, y):
            cnf.append([a, b, -y])
            cnf.append([a, -b, y])
            cnf.append([-a, b, y])
            cnf.append([-a, -b, -y])

        for gate in circuit.gates:
            y = signal_vars[gate.output]

            # An output stuck-at fault replaces the normal
            # gate equation with a constant constraint.
            if gate.output in forced_outputs:
                value = forced_outputs[gate.output]
                cnf.append([y if value else -y])
                continue

            inputs = [
                signal_vars[name]
                for name in gate.inputs
            ]

            # Replace only the selected gate input connection.
            # The original source signal remains unchanged.
            for index in range(len(inputs)):
                override_key = (gate.output, index)

                if override_key in input_overrides:
                    value = input_overrides[override_key]
                    forced_var = new_aux()

                    cnf.append([
                        forced_var if value else -forced_var
                    ])

                    inputs[index] = forced_var

            if gate.op == "AND":
                add_and(inputs, y)

            elif gate.op == "OR":
                add_or(inputs, y)

            elif gate.op == "NAND":
                temp = new_aux()
                add_and(inputs, temp)
                add_not(temp, y)

            elif gate.op == "NOR":
                temp = new_aux()
                add_or(inputs, temp)
                add_not(temp, y)

            elif gate.op == "NOT":
                add_not(inputs[0], y)

            elif gate.op == "BUF":
                add_buf(inputs[0], y)

            elif gate.op == "XOR":
                add_xor(inputs[0], inputs[1], y)

            elif gate.op == "XNOR":
                temp = new_aux()
                add_xor(inputs[0], inputs[1], temp)
                add_not(temp, y)

            elif gate.op == "CONST0":
                cnf.append([-y])

            elif gate.op == "CONST1":
                cnf.append([y])

            else:
                raise ValueError(
                    f"Unsupported gate: {gate.op}"
                )

        return next_var
