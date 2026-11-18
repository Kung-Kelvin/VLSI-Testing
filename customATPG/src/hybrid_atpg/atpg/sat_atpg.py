
from dataclasses import dataclass
from enum import Enum
from threading import Timer
from time import monotonic

from pysat.solvers import Solver

from hybrid_atpg.circuit.model import Circuit
from hybrid_atpg.faults.fault_model import Fault
from hybrid_atpg.atpg.fault_encoder import FaultEncoder


class ATPGStatus(Enum):
    TEST_FOUND = "test_found"
    UNTESTABLE = "untestable"
    SEARCH_INCOMPLETE = "search_incomplete"


@dataclass
class ATPGResult:
    fault: Fault
    status: ATPGStatus
    test_vector: dict[str, int] | None
    runtime_seconds: float
    solver_stats: dict


class SATATPGSolver:
    """
    Single-fault SAT-based ATPG solver.

    SAT:
        A detecting primary-input vector was found.

    UNSAT:
        The fault is untestable under the encoded circuit model.

    UNKNOWN:
        The search was interrupted or could not be completed.
    """

    def __init__(
        self,
        solver_name: str = "g3",
        fault_encoder: FaultEncoder | None = None,
    ):
        self.solver_name = solver_name
        self.fault_encoder = fault_encoder or FaultEncoder()

    def solve(
        self,
        circuit: Circuit,
        fault: Fault,
        timeout_seconds: float | None = None,
    ) -> ATPGResult:

        if timeout_seconds is not None and timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive.")

        # Build the good/faulty circuit SAT instance.
        encoded = self.fault_encoder.encode(circuit, fault)

        start_time = monotonic()
        timer = None

        with Solver(
            name=self.solver_name,
            bootstrap_with=encoded.cnf.clauses,
        ) as solver:

            if timeout_seconds is None:
                satisfiable = solver.solve()
            else:
                # Interrupt the solver when the time limit expires.
                timer = Timer(timeout_seconds, solver.interrupt)
                timer.daemon = True
                timer.start()

                try:
                    satisfiable = solver.solve_limited(
                        expect_interrupt=True
                    )
                finally:
                    timer.cancel()
                    solver.clear_interrupt()

            runtime = monotonic() - start_time
            stats = solver.accum_stats()

            if satisfiable is True:
                model = solver.get_model()

                if model is None:
                    raise RuntimeError(
                        "SAT solver reported SAT but returned no model."
                    )

                assignments = {
                    abs(literal): literal > 0
                    for literal in model
                }

                test_vector = {
                    signal: int(assignments.get(variable, False))
                    for signal, variable
                    in self._primary_input_vars(encoded, circuit).items()
                }

                return ATPGResult(
                    fault=fault,
                    status=ATPGStatus.TEST_FOUND,
                    test_vector=test_vector,
                    runtime_seconds=runtime,
                    solver_stats=stats,
                )

            if satisfiable is False:
                return ATPGResult(
                    fault=fault,
                    status=ATPGStatus.UNTESTABLE,
                    test_vector=None,
                    runtime_seconds=runtime,
                    solver_stats=stats,
                )

            # PySAT returns None when solve_limited is interrupted.
            return ATPGResult(
                fault=fault,
                status=ATPGStatus.SEARCH_INCOMPLETE,
                test_vector=None,
                runtime_seconds=runtime,
                solver_stats=stats,
            )

    @staticmethod
    def _primary_input_vars(encoded, circuit):
        """
        Return the shared primary-input variable mapping.

        Primary inputs are shared between good and faulty copies.
        """
        return {
            signal: encoded.good_signal_vars[signal]
            for signal in circuit.primary_inputs
        }
