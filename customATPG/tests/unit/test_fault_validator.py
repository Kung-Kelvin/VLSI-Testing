from hybrid_atpg.circuit.model import Circuit, Gate
from hybrid_atpg.faults.fault_model import (
    Fault,
    FaultLocation,
    FaultType,
)
from hybrid_atpg.faults.fault_validator import FaultValidator


def make_circuit():
    return Circuit(
        primary_inputs=("a", "b", "c"),
        gates=(
            Gate("AND", "g1", ("a", "b")),
            Gate("AND", "g2", ("g1", "c")),
        ),
        primary_outputs=("g2",),
    )


def test_valid_output_fault():
    circuit = make_circuit()

    faults = [
        Fault(
            FaultType.SA0,
            "g1",
            FaultLocation.OUTPUT,
        )
    ]

    report = FaultValidator.validate(circuit, faults)

    assert len(report.valid_faults) == 1
    assert not report.invalid_faults


def test_valid_input_branch_fault():
    circuit = make_circuit()

    faults = [
        Fault(
            FaultType.SA1,
            "g2",
            FaultLocation.INPUT,
            input_index=1,
        )
    ]

    report = FaultValidator.validate(circuit, faults)

    assert len(report.valid_faults) == 1
    assert not report.invalid_faults


def test_invalid_gate_id():
    circuit = make_circuit()

    faults = [
        Fault(
            FaultType.SA0,
            "g99",
            FaultLocation.OUTPUT,
        )
    ]

    report = FaultValidator.validate(circuit, faults)

    assert len(report.invalid_faults) == 1
    assert "does not exist" in report.invalid_faults[0].reason


def test_invalid_input_index():
    circuit = make_circuit()

    faults = [
        Fault(
            FaultType.SA0,
            "g1",
            FaultLocation.INPUT,
            input_index=2,
        )
    ]

    report = FaultValidator.validate(circuit, faults)

    assert len(report.invalid_faults) == 1
    assert "invalid" in report.invalid_faults[0].reason


def test_duplicate_faults():
    circuit = make_circuit()

    fault = Fault(
        FaultType.SA0,
        "g1",
        FaultLocation.OUTPUT,
    )

    report = FaultValidator.validate(circuit, [fault, fault])

    assert len(report.valid_faults) == 1
    assert len(report.duplicate_faults) == 1
