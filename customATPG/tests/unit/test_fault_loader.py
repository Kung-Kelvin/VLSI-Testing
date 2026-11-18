
import pytest

from hybrid_atpg.faults.fault_loader import FaultLoader
from hybrid_atpg.faults.fault_model import (
    FaultType,
    FaultLocation,
)


def test_load_fault_csv(tmp_path):
    csv_file = tmp_path / "faults.csv"

    csv_file.write_text(
        "FaultType, FaultSite\n"
        "sa1, 287/o\n"
        "sa1, 294/i2\n"
        "sa0, 759/o\n"
        "sa1, 659/i1\n",
        encoding="utf-8",
    )

    faults = FaultLoader.load(csv_file)

    assert len(faults) == 4

    assert faults[0].fault_type == FaultType.SA1
    assert faults[0].gate_id == "287"
    assert faults[0].location == FaultLocation.OUTPUT
    assert faults[0].site == "287/o"

    assert faults[1].fault_type == FaultType.SA1
    assert faults[1].gate_id == "294"
    assert faults[1].location == FaultLocation.INPUT
    assert faults[1].input_index == 2
    assert faults[1].site == "294/i2"

    assert faults[2].fault_type == FaultType.SA0
    assert faults[2].site == "759/o"

    assert faults[3].fault_type == FaultType.SA1
    assert faults[3].gate_id == "659"
    assert faults[3].location == FaultLocation.INPUT
    assert faults[3].input_index == 1
    assert faults[3].site == "659/i1"


def test_preserve_distinct_stuck_at_faults(tmp_path):
    csv_file = tmp_path / "faults.csv"

    csv_file.write_text(
        "FaultType,FaultSite\n"
        "sa0,287/o\n"
        "sa1,287/o\n",
        encoding="utf-8",
    )

    faults = FaultLoader.load(csv_file)

    assert len(faults) == 2
    assert faults[0].fault_type == FaultType.SA0
    assert faults[1].fault_type == FaultType.SA1


def test_invalid_fault_type(tmp_path):
    csv_file = tmp_path / "faults.csv"

    csv_file.write_text(
        "FaultType,FaultSite\n"
        "sa2,287/o\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        FaultLoader.load(csv_file)


def test_invalid_fault_site(tmp_path):
    csv_file = tmp_path / "faults.csv"

    csv_file.write_text(
        "FaultType,FaultSite\n"
        "sa1,287/x\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        FaultLoader.load(csv_file)


def test_missing_fault_file():
    with pytest.raises(FileNotFoundError):
        FaultLoader.load("nonexistent_faults.csv")
