
import re
from pathlib import Path

from kyupy import bench

from hybrid_atpg.circuit.model import Circuit, Gate


class BenchLoader:
    """Loads a BENCH file through KyuPy into the internal Circuit model."""

    GATE_KIND_PATTERN = re.compile(
        r"^(AND|OR|NAND|NOR|XOR|XNOR|INV|BUF)(\d+)$"
    )

    @classmethod
    def load(cls, path: str | Path) -> Circuit:
        path = Path(path)

        if not path.is_file():
            raise FileNotFoundError(path)

        kyupy_circuit = bench.load(path)
        return cls.from_kyupy(kyupy_circuit)

    @classmethod
    def from_kyupy(cls, source) -> Circuit:
        # KyuPy uses fork nodes to represent signals and fanout.
        io_nodes = [
            node for node in source.io_nodes
            if node.kind == "__fork__"
        ]

        primary_inputs = tuple(
            str(node.name)
            for node in io_nodes
            if not node.ins
        )

        primary_outputs = tuple(
            str(node.name)
            for node in io_nodes
            if not node.outs
        )

        if not primary_inputs:
            raise ValueError("Circuit has no primary inputs.")

        if not primary_outputs:
            raise ValueError("Circuit has no primary outputs.")

        gates = []

        for node in source.nodes:
            if node.kind == "__fork__":
                continue

            gate_id = str(node.name)
            kind = str(node.kind)

            match = cls.GATE_KIND_PATTERN.fullmatch(kind)

            if not match:
                raise ValueError(
                    f"Unsupported KyuPy gate kind "
                    f"{kind!r} at gate {gate_id!r}."
                )

            operation = match.group(1)
            operation = {
                "INV": "NOT",
                "BUF": "BUF",
            }.get(operation, operation)

            # Read each input connection in its original pin order.
            input_connections = []

            for line_index in node.ins:
                line = source.lines[line_index]

                if line.reader != node:
                    raise ValueError(
                        f"Invalid input connection at gate {gate_id}."
                    )

                if line.driver.kind != "__fork__":
                    raise ValueError(
                        f"Expected a fork signal at input of "
                        f"gate {gate_id}, pin {line.reader_pin}."
                    )

                input_connections.append(
                    (line.reader_pin, str(line.driver.name))
                )

            input_connections.sort(key=lambda item: item[0])

            pin_indices = [
                pin for pin, _ in input_connections
            ]

            if pin_indices != list(range(len(input_connections))):
                raise ValueError(
                    f"Invalid or non-contiguous input pins "
                    f"at gate {gate_id}: {pin_indices}"
                )

            inputs = tuple(
                signal for _, signal in input_connections
            )

            # BENCH logic gates have one output.
            if len(node.outs) != 1:
                raise ValueError(
                    f"Expected one output at gate {gate_id}, "
                    f"found {len(node.outs)}."
                )

            output_line = source.lines[node.outs[0]]

            if output_line.driver != node:
                raise ValueError(
                    f"Invalid output connection at gate {gate_id}."
                )

            if output_line.reader.kind != "__fork__":
                raise ValueError(
                    f"Expected an output fork at gate {gate_id}."
                )

            output_signal = str(output_line.reader.name)

            if output_signal != gate_id:
                raise ValueError(
                    f"Gate ID/output signal mismatch: "
                    f"{gate_id!r} != {output_signal!r}"
                )

            gates.append(
                Gate(
                    op=operation,
                    output=output_signal,
                    inputs=inputs,
                )
            )

        return Circuit(
            primary_inputs=primary_inputs,
            gates=tuple(gates),
            primary_outputs=primary_outputs,
        )
