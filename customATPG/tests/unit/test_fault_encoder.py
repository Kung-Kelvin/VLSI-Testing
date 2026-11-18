
import pytest
from pysat.solvers import Solver

from hybrid_atpg.circuit.model import Circuit, Gate
from hybrid_atpg.faults.fault_model import (
    Fault,
    FaultLocation,
    FaultType,
)
from hybrid_atpg.atpg.fault_encoder import FaultEncoder


def make_circuit():
    return Circuit(
        primary_inputs=("a", "b", "c"),
        gates=(
            Gate("AND", "g1", ("a", "b")),
            Gate("OR", "g2", ("g1", "c")),
            Gate("BUF", "g3", ("a",)),
        ),
        primary_outputs=("g2", "g3"),
    )


def is_satisfiable(encoded):
    with Solver(
        name="g3",
        bootstrap_with=encoded.cnf.clauses,
    ) as solver:
        return solver.solve()


def get_detecting_input(encoded, circuit):
    with Solver(
        name="g3",
        bootstrap_with=encoded.cnf.clauses,
    ) as solver:
        assert solver.solve()

        model = set(solver.get_model())

    return {
        signal: int(encoded.good_signal_vars[signal] in model)
        for signal in circuit.primary_inputs
    }


@pytest.mark.parametrize(
    "fault_type",
    [
        FaultType.SA0,
        FaultType.SA1,
    ],
)
def test_output_stuck_at_fault(fault_type):
    circuit = make_circuit()

    fault = Fault(
        fault_type,
        "g1",
        FaultLocation.OUTPUT,
    )

    encoded = FaultEncoder().encode(circuit, fault)

    model_values = get_model_values(encoded)

    good = encoded.good_signal_vars
    faulty = encoded.faulty_signal_vars

    good_g1 = get_signal_value(model_values, good, "g1")
    faulty_g1 = get_signal_value(model_values, faulty, "g1")

    # Fault activation.
    if fault_type == FaultType.SA0:
        assert good_g1 == 1
        assert faulty_g1 == 0
    else:
        assert good_g1 == 0
        assert faulty_g1 == 1

    # Fault propagation and observation.
    assert get_signal_value(model_values, good, "g2") != (
        get_signal_value(model_values, faulty, "g2")
    )





def test_input_branch_fault_is_local():
    circuit = make_circuit()

    fault = Fault(
        FaultType.SA0,
        "g1",
        FaultLocation.INPUT,
        input_index=0,
    )

    encoded = FaultEncoder().encode(circuit, fault)

    model_values = get_model_values(encoded)

    good = encoded.good_signal_vars
    faulty = encoded.faulty_signal_vars

    # The original source signal is shared.
    assert good["a"] == faulty["a"]

    # The selected input branch activates the fault.
    assert get_signal_value(model_values, good, "g1") == 1
    assert get_signal_value(model_values, faulty, "g1") == 0

    # The unaffected fanout branch retains its behavior.
    assert get_signal_value(model_values, good, "g3") == (
        get_signal_value(model_values, faulty, "g3")
    )

    # The fault is observable at g2.
    assert get_signal_value(model_values, good, "g2") != (
        get_signal_value(model_values, faulty, "g2")
    )



def test_untestable_fault_is_unsatisfiable():
    circuit = Circuit(
        primary_inputs=("a", "b"),
        gates=(
            Gate("AND", "g1", ("a", "b")),
            Gate("NOT", "g2", ("g1",)),
            Gate("BUF", "dead", ("a",)),
        ),
        primary_outputs=("g2",),
    )

    fault = Fault(
        FaultType.SA0,
        "dead",
        FaultLocation.OUTPUT,
    )

    encoded = FaultEncoder().encode(circuit, fault)

    assert not is_satisfiable(encoded)


def test_invalid_input_index_is_rejected():
    circuit = make_circuit()

    fault = Fault(
        FaultType.SA0,
        "g1",
        FaultLocation.INPUT,
        input_index=2,
    )

    with pytest.raises(ValueError, match="Invalid input index"):
        FaultEncoder().encode(circuit, fault)


def test_unknown_gate_is_rejected():
    circuit = make_circuit()

    fault = Fault(
        FaultType.SA0,
        "unknown",
        FaultLocation.OUTPUT,
    )

    with pytest.raises(ValueError, match="unknown gate"):
        FaultEncoder().encode(circuit, fault)


def get_model_values(encoded):
    with Solver(
        name="g3",
        bootstrap_with=encoded.cnf.clauses,
    ) as solver:
        assert solver.solve()

        model = solver.get_model()

    return {
        abs(literal): int(literal > 0)
        for literal in model
    }


def get_signal_value(model_values, signal_vars, signal):
    return model_values[signal_vars[signal]]
