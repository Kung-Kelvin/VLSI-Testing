
from hybrid_atpg.circuit.bench_loader import BenchLoader


def test_load_small_bench(tmp_path):
    bench_file = tmp_path / "small.bench"

    bench_file.write_text(
        """
        INPUT(a)
        INPUT(b)
        OUTPUT(y)

        n1 = AND(a, b)
        y = NOT(n1)
        """,
        encoding="utf-8",
    )

    circuit = BenchLoader.load(bench_file)

    assert set(circuit.primary_inputs) == {"a", "b"}
    assert circuit.primary_outputs == ("y",)

    assert len(circuit.gates) == 2

    assert circuit.gates[0].op == "AND"
    assert circuit.gates[0].output == "n1"
    assert circuit.gates[0].inputs == ("a", "b")

    assert circuit.gates[1].op == "NOT"
    assert circuit.gates[1].output == "y"
    assert circuit.gates[1].inputs == ("n1",)


def test_load_c880_bench():
    circuit = BenchLoader.load(
        "../fsim-contest.github/fsim-contest.github/"
        "data.nogit/c880.bench"
    )

    assert len(circuit.primary_inputs) == 60
    assert len(circuit.primary_outputs) == 26
    assert len(circuit.gates) == 383

    gate_map = {
        gate.output: gate
        for gate in circuit.gates
    }

    assert gate_map["287"].op == "AND"
    assert gate_map["287"].inputs == ("29", "75", "80")

    assert gate_map["294"].op == "AND"
    assert gate_map["294"].inputs == ("59", "75", "42")


def test_numeric_signal_names_are_preserved():
    circuit = BenchLoader.load(
        "../fsim-contest.github/fsim-contest.github/"
        "data.nogit/c880.bench"
    )

    gate_ids = {gate.output for gate in circuit.gates}

    assert "287" in gate_ids
    assert "294" in gate_ids
    assert "850" in circuit.primary_outputs
