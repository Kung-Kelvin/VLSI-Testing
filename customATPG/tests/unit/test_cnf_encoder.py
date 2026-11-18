
import itertools

import pytest
from pysat.solvers import Solver

from hybrid_atpg.circuit.model import Circuit, Gate
from hybrid_atpg.atpg.cnf_encoder import CNFEncoder


def check_gate(op, inputs, expected):
    circuit = Circuit(
        primary_inputs=("a", "b"),
        gates=(Gate(op, "y", inputs),),
        primary_outputs=("y",),
    )

    encoded = CNFEncoder().encode(circuit)

    a = encoded.signal_var("a")
    b = encoded.signal_var("b")
    y = encoded.signal_var("y")

    with Solver(
        name="g3",
        bootstrap_with=encoded.cnf.clauses,
    ) as solver:

        for av, bv in itertools.product((0, 1), repeat=2):
            assumptions = [
                a if av else -a,
                b if bv else -b,
            ]

            result = solver.solve(assumptions=assumptions)

            assert result is True

            model = solver.get_model()
            assignment = {abs(v): v > 0 for v in model}

            expected_value = expected(av, bv)
            actual_value = assignment[y]

            assert actual_value == bool(expected_value), (
                f"{op} failed for inputs {av}, {bv}"
            )


@pytest.mark.parametrize(
    "op,expected",
    [
        ("AND", lambda a, b: a & b),
        ("OR", lambda a, b: a | b),
        ("NAND", lambda a, b: not (a & b)),
        ("NOR", lambda a, b: not (a | b)),
        ("XOR", lambda a, b: a ^ b),
        ("XNOR", lambda a, b: not (a ^ b)),
    ],
)
def test_two_input_gates(op, expected):
    check_gate(op, ("a", "b"), expected)


@pytest.mark.parametrize(
    "op,expected",
    [
        ("NOT", lambda a, b: not a),
        ("BUF", lambda a, b: a),
    ],
)
def test_single_input_gates(op, expected):
    check_gate(op, ("a",), expected)


@pytest.mark.parametrize(
    "op,expected",
    [
        ("CONST0", 0),
        ("CONST1", 1),
    ],
)
def test_constant_gates(op, expected):
    circuit = Circuit(
        primary_inputs=("a",),
        gates=(Gate(op, "y", ()),),
        primary_outputs=("y",),
    )

    encoded = CNFEncoder().encode(circuit)
    y = encoded.signal_var("y")

    with Solver(
        name="g3",
        bootstrap_with=encoded.cnf.clauses,
    ) as solver:
        assert solver.solve()
        model = solver.get_model()
        assignment = {abs(v): v > 0 for v in model}

        assert assignment[y] == bool(expected)


def test_reconvergent_circuit():
    circuit = Circuit(
        primary_inputs=("a", "b"),
        gates=(
            Gate("AND", "n1", ("a", "b")),
            Gate("OR", "n2", ("a", "b")),
            Gate("XOR", "y", ("n1", "n2")),
        ),
        primary_outputs=("y",),
    )

    encoded = CNFEncoder().encode(circuit)

    a = encoded.signal_var("a")
    b = encoded.signal_var("b")
    y = encoded.signal_var("y")

    with Solver(
        name="g3",
        bootstrap_with=encoded.cnf.clauses,
    ) as solver:
        for av, bv in itertools.product((0, 1), repeat=2):
            assert solver.solve(
                assumptions=[
                    a if av else -a,
                    b if bv else -b,
                ]
            )

            model = solver.get_model()
            assignment = {abs(v): v > 0 for v in model}

            expected = (av & bv) ^ (av | bv)
            assert assignment[y] == bool(expected)


def test_invalid_gate_order_is_rejected():
    with pytest.raises(ValueError):
        Circuit(
            primary_inputs=("a", "b"),
            gates=(
                Gate("AND", "n1", ("a", "missing")),
            ),
            primary_outputs=("n1",),
        )

def test_four_input_gates():
    """Verify gates with more than two inputs."""

    cases = [
        ("AND", lambda values: all(values)),
        ("OR", lambda values: any(values)),
        ("NAND", lambda values: not all(values)),
        ("NOR", lambda values: not any(values)),
    ]

    for op, expected in cases:
        inputs = ("a", "b", "c", "d")

        circuit = Circuit(
            primary_inputs=inputs,
            gates=(Gate(op, "y", inputs),),
            primary_outputs=("y",),
        )

        encoded = CNFEncoder().encode(circuit)

        input_vars = [
            encoded.signal_var(name) for name in inputs
        ]
        output_var = encoded.signal_var("y")

        with Solver(
            name="g3",
            bootstrap_with=encoded.cnf.clauses,
        ) as solver:

            for values in itertools.product((0, 1), repeat=4):
                assumptions = [
                    var if value else -var
                    for var, value in zip(input_vars, values)
                ]

                assert solver.solve(assumptions=assumptions)

                model = solver.get_model()
                assignment = {
                    abs(v): v > 0 for v in model
                }

                assert assignment[output_var] == bool(expected(values)), (
                    f"{op} failed for inputs {values}"
                )


def test_shared_signal_fanout():
    """Verify multiple gates can use the same signal."""

    circuit = Circuit(
        primary_inputs=("a", "b", "c"),
        gates=(
            Gate("AND", "n1", ("a", "b")),
            Gate("OR", "y1", ("n1", "c")),
            Gate("XOR", "y2", ("n1", "c")),
        ),
        primary_outputs=("y1", "y2"),
    )

    encoded = CNFEncoder().encode(circuit)

    input_vars = [
        encoded.signal_var(name)
        for name in ("a", "b", "c")
    ]

    y1 = encoded.signal_var("y1")
    y2 = encoded.signal_var("y2")

    with Solver(
        name="g3",
        bootstrap_with=encoded.cnf.clauses,
    ) as solver:

        for values in itertools.product((0, 1), repeat=3):
            assumptions = [
                var if value else -var
                for var, value in zip(input_vars, values)
            ]

            assert solver.solve(assumptions=assumptions)

            model = solver.get_model()
            assignment = {
                abs(v): v > 0 for v in model
            }

            n1 = values[0] & values[1]

            assert assignment[y1] == bool(n1 | values[2])
            assert assignment[y2] == bool(n1 ^ values[2])


def test_numeric_signal_names_and_multiple_outputs():
    """Verify numeric signal identifiers and multiple POs."""

    circuit = Circuit(
        primary_inputs=("1", "8", "13"),
        gates=(
            Gate("AND", "287", ("1", "8")),
            Gate("OR", "294", ("287", "13")),
            Gate("BUF", "388", ("287",)),
            Gate("BUF", "389", ("294",)),
        ),
        primary_outputs=("388", "389"),
    )

    encoded = CNFEncoder().encode(circuit)

    input_vars = [
        encoded.signal_var(name)
        for name in ("1", "8", "13")
    ]

    y1 = encoded.signal_var("388")
    y2 = encoded.signal_var("389")

    with Solver(
        name="g3",
        bootstrap_with=encoded.cnf.clauses,
    ) as solver:

        for values in itertools.product((0, 1), repeat=3):
            assumptions = [
                var if value else -var
                for var, value in zip(input_vars, values)
            ]

            assert solver.solve(assumptions=assumptions)

            model = solver.get_model()
            assignment = {
                abs(v): v > 0 for v in model
            }

            n1 = values[0] & values[1]
            n2 = n1 | values[2]

            assert assignment[y1] == bool(n1)
            assert assignment[y2] == bool(n2)
