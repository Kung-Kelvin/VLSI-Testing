
import pytest

from hybrid_atpg.circuit.model import Circuit, Gate
from hybrid_atpg.faults.fault_model import (
    Fault,
    FaultLocation,
    FaultType,
)
from hybrid_atpg.atpg.sat_atpg import (
    ATPGStatus,
    SATATPGSolver,
)


def make_circuit():
    return Circuit(
        primary_inputs=("a", "b", "c"),
        gates=(
            Gate("AND", "g1", ("a", "b")),
            Gate("OR", "g2", ("g1", "c")),
            Gate("BUF", "g3", ("a",)),
            Gate("BUF", "dead", ("b",)),
        ),
        primary_outputs=("g2", "g3"),
    )


@pytest.mark.parametrize(
    ("fault_type", "location", "gate_id", "input_index"),
    [
        (FaultType.SA0, FaultLocation.OUTPUT, "g1", None),
        (FaultType.SA1, FaultLocation.OUTPUT, "g1", None),
        (FaultType.SA0, FaultLocation.INPUT, "g1", 0),
        (FaultType.SA1, FaultLocation.INPUT, "g1", 0),
    ],
)
def test_detectable_faults_generate_test_vectors(
    fault_type,
    location,
    gate_id,
    input_index,
):
    circuit = make_circuit()

    fault = Fault(
        fault_type=fault_type,
        gate_id=gate_id,
        location=location,
        input_index=input_index,
    )

    solver = SATATPGSolver()
    result = solver.solve(circuit, fault)

    assert result.status == ATPGStatus.TEST_FOUND
    assert result.test_vector is not None

    assert set(result.test_vector) == {"a", "b", "c"}
    assert all(value in (0, 1) for value in result.test_vector.values())
    assert result.runtime_seconds >= 0


def test_untestable_fault_returns_unsat():
    circuit = make_circuit()

    fault = Fault(
        fault_type=FaultType.SA0,
        gate_id="dead",
        location=FaultLocation.OUTPUT,
    )

    solver = SATATPGSolver()
    result = solver.solve(circuit, fault)

    assert result.status == ATPGStatus.UNTESTABLE
    assert result.test_vector is None


def test_invalid_timeout_is_rejected():
    circuit = make_circuit()

    fault = Fault(
        fault_type=FaultType.SA0,
        gate_id="g1",
        location=FaultLocation.OUTPUT,
    )

    solver = SATATPGSolver()

    with pytest.raises(ValueError):
        solver.solve(circuit, fault, timeout_seconds=0)
