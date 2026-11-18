
import traceback
import numpy as np

from kyupy import bench, logic
from kyupy.logic_sim import LogicSim2V


# ============================================================
# 1. COMMON SIMULATION UTILITIES
# ============================================================

ERRORS = []
PASSED = []


def record_test(name, function):
    """Execute one validation and record its result."""
    try:
        function()
        PASSED.append(name)
    except Exception as exc:
        ERRORS.append({
            "test": name,
            "error": repr(exc),
            "traceback": traceback.format_exc()
        })


def make_vectors(n_inputs):
    """Generate all binary combinations of n_inputs."""
    count = 2 ** n_inputs

    return np.array([
        [(i >> (n_inputs - 1 - j)) & 1 for j in range(n_inputs)]
        for i in range(count)
    ], dtype=np.uint8)


def simulate(
    circuit,
    input_vectors,
    fault_line=-1,
    fault_model=2,
    fault_mask=None
):
    """
    Run KyuPy LogicSim2V.

    Framework-facing inputs and outputs use binary 0/1.
    KyuPy patterns use its multi-valued ZERO/ONE encoding.
    """

    input_vectors = np.asarray(input_vectors, dtype=np.uint8)

    if input_vectors.ndim != 2:
        raise ValueError("Input vectors must be a 2D array.")

    if input_vectors.shape[1] != len(circuit.io_nodes):
        # This check is intentionally not used: io_nodes includes
        # both primary inputs and outputs in KyuPy.
        pass

    simulator = LogicSim2V(
        circuit,
        sims=len(input_vectors),
        strip_forks=False
    )

    patterns = simulator.allocate()

    encoded_inputs = np.where(
        input_vectors == 1,
        logic.ONE,
        logic.ZERO
    ).astype(np.uint8)

    if encoded_inputs.shape[1] != len(simulator.pippi_s_locs):
        raise ValueError(
            f"Input count mismatch: received {encoded_inputs.shape[1]}, "
            f"expected {len(simulator.pippi_s_locs)}"
        )

    patterns[simulator.pippi_s_locs] = encoded_inputs.T

    simulator.simulate(
        patterns,
        fault_line=fault_line,
        fault_model=fault_model,
        fault_mask=fault_mask
    )

    outputs = (
        patterns[simulator.poppo_s_locs].T == logic.ONE
    ).astype(np.uint8)

    return outputs


def parse(text):
    """Parse a BENCH circuit."""
    return bench.parse(text)


def assert_outputs(actual, expected, description):
    expected = np.asarray(expected, dtype=np.uint8)

    if actual.shape != expected.shape:
        raise AssertionError(
            f"{description}: shape mismatch. "
            f"Actual={actual.shape}, expected={expected.shape}"
        )

    if not np.array_equal(actual, expected):
        differences = np.argwhere(actual != expected)

        raise AssertionError(
            f"{description}: output mismatch.\n"
            f"Actual:\n{actual}\n"
            f"Expected:\n{expected}\n"
            f"Differing positions:\n{differences}"
        )


# ============================================================
# 2. TEST: KyuPy API AND BASIC BENCH PARSING
# ============================================================

def test_basic_api():
    circuit = parse("""
        INPUT(A)
        INPUT(B)
        OUTPUT(Y)

        Y = AND(A, B)
    """)

    if "Y" not in circuit.cells:
        raise AssertionError("Expected gate Y was not parsed.")

    if len(circuit.cells["Y"].ins) != 2:
        raise AssertionError("AND gate should have two inputs.")

    if len(circuit.cells["Y"].outs) != 1:
        raise AssertionError("AND gate should have one output.")

    simulator = LogicSim2V(
        circuit,
        sims=4,
        strip_forks=False
    )

    if simulator.allocate().size == 0:
        raise AssertionError("Simulator allocation is empty.")


# ============================================================
# 3. TEST: GOLDEN SIMULATION
# ============================================================

def test_golden_simulation():
    circuit = parse("""
        INPUT(A)
        INPUT(B)
        INPUT(C)

        OUTPUT(Y1)
        OUTPUT(Y2)

        N1 = BUF(A)
        Y1 = AND(N1, B)
        Y2 = OR(N1, C)
    """)

    vectors = make_vectors(3)

    expected = np.array([
    [0, 0],  # 000
    [0, 1],  # 001
    [0, 0],  # 010
    [0, 1],  # 011
    [0, 1],  # 100
    [0, 1],  # 101
    [1, 1],  # 110
    [1, 1],  # 111
], dtype=np.uint8)

    actual = simulate(circuit, vectors)

    assert_outputs(
        actual,
        expected,
        "Golden simulation"
    )


# ============================================================
# 4. TEST: FANOUT STRUCTURE AND BRANCH FAULT INJECTION
# ============================================================

def test_fanout_branch_faults():
    circuit = parse("""
        INPUT(A)
        INPUT(B)
        INPUT(C)

        OUTPUT(Y1)
        OUTPUT(Y2)

        N1 = BUF(A)
        Y1 = AND(N1, B)
        Y2 = OR(N1, C)
    """)

    vectors = make_vectors(3)

    # The common source and the two fanout branches must
    # be represented by distinct logical line indices.

    source_line = int(circuit.cells["N1"].outs[0])
    y1_branch = int(circuit.cells["Y1"].ins[0])
    y2_branch = int(circuit.cells["Y2"].ins[0])

    if y1_branch == y2_branch:
        raise AssertionError(
            "The two fanout branches do not have distinct line indices."
        )

    if y1_branch == source_line or y2_branch == source_line:
        raise AssertionError(
            "Expected separate source and fanout branch line indices."
        )

    golden = simulate(circuit, vectors)

    # Expected golden values:
    # Y1 = A AND B
    # Y2 = A OR C

    expected_golden = np.column_stack((
        vectors[:, 0] & vectors[:, 1],
        vectors[:, 0] | vectors[:, 2]
    ))

    assert_outputs(
        golden,
        expected_golden,
        "Fanout golden outputs"
    )

    # --------------------------------------------------------
    # Fault on Y1 branch
    # --------------------------------------------------------

    # SA0: Y1 branch forced to 0.
    expected_y1_sa0 = expected_golden.copy()
    expected_y1_sa0[:, 0] = 0

    actual_y1_sa0 = simulate(
        circuit,
        vectors,
        fault_line=y1_branch,
        fault_model=0
    )

    assert_outputs(
        actual_y1_sa0,
        expected_y1_sa0,
        "Y1 branch SA0"
    )

    # SA1: Y1 branch forced to 1.
    expected_y1_sa1 = expected_golden.copy()
    expected_y1_sa1[:, 0] = vectors[:, 1]

    actual_y1_sa1 = simulate(
        circuit,
        vectors,
        fault_line=y1_branch,
        fault_model=1
    )

    assert_outputs(
        actual_y1_sa1,
        expected_y1_sa1,
        "Y1 branch SA1"
    )

    # --------------------------------------------------------
    # Fault on Y2 branch
    # --------------------------------------------------------

    # SA0: Y2 branch forced to 0.
    expected_y2_sa0 = expected_golden.copy()
    expected_y2_sa0[:, 1] = vectors[:, 2]

    actual_y2_sa0 = simulate(
        circuit,
        vectors,
        fault_line=y2_branch,
        fault_model=0
    )

    assert_outputs(
        actual_y2_sa0,
        expected_y2_sa0,
        "Y2 branch SA0"
    )

    # SA1: Y2 branch forced to 1.
    expected_y2_sa1 = expected_golden.copy()
    expected_y2_sa1[:, 1] = 1

    actual_y2_sa1 = simulate(
        circuit,
        vectors,
        fault_line=y2_branch,
        fault_model=1
    )

    assert_outputs(
        actual_y2_sa1,
        expected_y2_sa1,
        "Y2 branch SA1"
    )


# ============================================================
# 5. TEST: RECONVERGENT CIRCUIT
# ============================================================

def test_reconvergent_circuit():
    circuit = parse("""
        INPUT(A)
        INPUT(B)
        INPUT(C)

        OUTPUT(Y)

        N1 = AND(A, B)
        N2 = OR(A, C)
        Y = XOR(N1, N2)
    """)

    vectors = make_vectors(3)

    n1 = vectors[:, 0] & vectors[:, 1]
    n2 = vectors[:, 0] | vectors[:, 2]

    expected = (n1 ^ n2).reshape(-1, 1)

    actual = simulate(circuit, vectors)

    assert_outputs(
        actual,
        expected,
        "Reconvergent circuit"
    )


# ============================================================
# 6. TEST: STANDARD GATE TYPES
# ============================================================

def test_gate_types():

    binary_vectors = make_vectors(2)

    a = binary_vectors[:, 0]
    b = binary_vectors[:, 1]

    unary_vectors = make_vectors(1)
    x = unary_vectors[:, 0]

    binary_gates = {
        "AND": a & b,
        "OR": a | b,
        "NAND": 1 - (a & b),
        "NOR": 1 - (a | b),
        "XOR": a ^ b,
        "XNOR": 1 - (a ^ b),
    }

    unary_gates = {
        "NOT": 1 - x,
        "BUF": x,
    }

    for gate, expected in binary_gates.items():
        circuit = parse(f"""
            INPUT(A)
            INPUT(B)
            OUTPUT(Y)

            Y = {gate}(A, B)
        """)

        actual = simulate(
            circuit,
            binary_vectors
        )

        assert_outputs(
            actual,
            expected.reshape(-1, 1),
            f"{gate} gate"
        )

    for gate, expected in unary_gates.items():
        circuit = parse(f"""
            INPUT(A)
            OUTPUT(Y)

            Y = {gate}(A)
        """)

        actual = simulate(
            circuit,
            unary_vectors
        )

        assert_outputs(
            actual,
            expected.reshape(-1, 1),
            f"{gate} gate"
        )


# ============================================================
# 7. TEST: CONSTANT LOGIC VALUES
# ============================================================

# def test_constant_gates():
#     circuit = parse("""
#         INPUT(A)

#         OUTPUT(Y0)
#         OUTPUT(Y1)

#         Y0 = 0
#         Y1 = 1
#     """)

#     vectors = make_vectors(1)

#     expected = np.array([
#         [0, 1],
#         [0, 1],
#     ], dtype=np.uint8)

#     actual = simulate(circuit, vectors)

#     assert_outputs(
#         actual,
#         expected,
#         "Constant logic values"
#     )


# ============================================================
# 8. TEST: FAULT DETECTION ACROSS ALL PRIMARY OUTPUTS
# ============================================================

def test_multi_po_fault_detection():
    circuit = parse("""
        INPUT(A)
        INPUT(B)
        INPUT(C)

        OUTPUT(Y1)
        OUTPUT(Y2)

        N1 = AND(A, B)
        Y1 = BUF(N1)
        Y2 = OR(N1, C)
    """)

    vectors = make_vectors(3)

    golden = simulate(circuit, vectors)

    fault_line = int(circuit.cells["N1"].outs[0])

    faulty = simulate(
        circuit,
        vectors,
        fault_line=fault_line,
        fault_model=0
    )

    differences = golden != faulty

    # Both POs must be represented.
    if differences.shape != (8, 2):
        raise AssertionError(
            f"Unexpected PO difference shape: {differences.shape}"
        )

    # At least one pattern must detect the fault at a PO.
    if not np.any(differences):
        raise AssertionError(
            "Expected SA0 fault was not detected at any PO."
        )

    # For this circuit, the SA0 fault on N1 affects both
    # outputs for some input combinations.
    if not np.any(differences[:, 0]):
        raise AssertionError("Fault was never observed at Y1.")

    if not np.any(differences[:, 1]):
        raise AssertionError("Fault was never observed at Y2.")

    # Detection is a vector-level result:
    detected = np.any(differences, axis=1)

    expected_detected = np.array([
    False,
    False,
    False,
    False,
    False,
    False,
    True,
    True
])

    if not np.array_equal(detected, expected_detected):
        raise AssertionError(
            f"Unexpected detection vector: {detected}"
        )


# ============================================================
# 9. TEST: FAULT MASK / BIT-PARALLEL LANE SELECTION
# ============================================================

def test_fault_mask():
    circuit = parse("""
        INPUT(A)
        INPUT(B)
        INPUT(C)

        OUTPUT(Y)

        N1 = AND(A, B)
        Y = OR(N1, C)
    """)

    vectors = make_vectors(3)

    golden = simulate(circuit, vectors)

    fault_line = int(circuit.cells["N1"].outs[0])

    # Pattern index 6 corresponds to A=1, B=1, C=0.
    # It is the only pattern in this set that exposes SA0.

    selected_lane = 6

    lane_selection = np.zeros(len(vectors), dtype=np.uint8)
    lane_selection[selected_lane] = 1

    # Pack simulation lanes using NumPy's bit ordering.
    fault_mask = np.packbits(lane_selection, bitorder='little').astype(np.uint8)

    faulty = simulate(
        circuit,
        vectors,
        fault_line=fault_line,
        fault_model=0,
        fault_mask=fault_mask
    )

    expected = golden.copy()
    expected[selected_lane, 0] = 0

    assert_outputs(
        faulty,
        expected,
        "Selective fault-mask injection"
    )


# ============================================================
# 10. TEST: REPEATED FAULT SIMULATIONS
# ============================================================

def test_repeated_fault_simulations():
    circuit = parse("""
        INPUT(A)
        INPUT(B)
        INPUT(C)

        OUTPUT(Y)

        N1 = AND(A, B)
        Y = OR(N1, C)
    """)

    vectors = make_vectors(3)

    golden = simulate(circuit, vectors)

    fault_line = int(circuit.cells["N1"].outs[0])

    sa0_first = simulate(
        circuit,
        vectors,
        fault_line=fault_line,
        fault_model=0
    )

    sa1 = simulate(
        circuit,
        vectors,
        fault_line=fault_line,
        fault_model=1
    )

    sa0_second = simulate(
        circuit,
        vectors,
        fault_line=fault_line,
        fault_model=0
    )

    assert_outputs(
        sa0_first,
        sa0_second,
        "Repeated SA0 simulation consistency"
    )

    if np.array_equal(golden, sa0_first):
        raise AssertionError("SA0 simulation produced no observable change.")

    if np.array_equal(golden, sa1):
        raise AssertionError("SA1 simulation produced no observable change.")


# ============================================================
# 11. RUN ALL VALIDATIONS
# ============================================================

def main():

    tests = [
        ("Basic API and BENCH parsing", test_basic_api),
        ("Golden simulation", test_golden_simulation),
        ("Fanout branch fault injection", test_fanout_branch_faults),
        ("Reconvergent circuit", test_reconvergent_circuit),
        ("Standard gate types", test_gate_types),
        # ("Constant logic values", test_constant_gates),
        ("Multi-PO fault detection", test_multi_po_fault_detection),
        ("Fault mask / bit-parallel lane selection", test_fault_mask),
        ("Repeated fault simulations", test_repeated_fault_simulations),
    ]

    for name, function in tests:
        record_test(name, function)

    if ERRORS:
        print("\nERROR")
        print("=" * 60)

        for index, error in enumerate(ERRORS, start=1):
            print(f"\n[{index}] {error['test']}")
            print(f"Error: {error['error']}")
            print(error["traceback"])

        print("=" * 60)
        print(f"Failed: {len(ERRORS)} / {len(tests)}")
        print(f"Passed: {len(PASSED)} / {len(tests)}")

        raise SystemExit(1)

    print("OK")


if __name__ == "__main__":
    main()
