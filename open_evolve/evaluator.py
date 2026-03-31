from .ground_truth import dijkstra_ref
from .executor import run_candidate
import time
import difflib
import ast
import logging

logger = logging.getLogger(__name__)


ERROR_PENALTY = -1e9
WRONG_PENALTY = -1e6

# scoring weights
TIME_WEIGHT = 0.7
MEM_WEIGHT = 0.3
SIMILARITY_PENALTY = 1200.0


def score_candidate(code: str, test_cases, timeout_per_case: float = 2.0, baseline_code: str = None):
    total_runtime = 0.0
    total_peak = 0
    for graph, src in test_cases:
        ok, out, runtime, peak, err = run_candidate(code, graph, src, timeout=timeout_per_case)
        if not ok:
            return ERROR_PENALTY, {'error': err}
        ref = dijkstra_ref(graph, src)
        if out is None:
            return WRONG_PENALTY, {'error': 'None result'}
        try:
            for k in ref:
                a = float(ref[k])
                b = float(out.get(k, float('inf')))
                if abs(a - b) > 1e-6 and not (a == float('inf') and b == float('inf')):
                    return WRONG_PENALTY, {'mismatch_at': k, 'expected': a, 'got': b}
        except Exception as e:
            return WRONG_PENALTY, {'error': str(e)}
        total_runtime += runtime
        total_peak += peak

    # similarity to baseline using AST structural comparison
    if baseline_code is None:
        baseline_code = "from open_evolve.ground_truth import dijkstra_ref\ndef dijkstra(graph, source):\n    return dijkstra_ref(graph, source)"
    try:
        ast_code = ast.parse(code)
        ast_base = ast.parse(baseline_code)
        ast_s = ast.dump(ast_code, include_attributes=False)
        ast_b = ast.dump(ast_base, include_attributes=False)
        sim = difflib.SequenceMatcher(None, ast_s, ast_b).ratio()
    except Exception:
        logger.exception("AST parse failed for similarity check; falling back to text ratio")
        sim = difflib.SequenceMatcher(None, code, baseline_code).ratio()
    sim_pen = sim * SIMILARITY_PENALTY

    # convert peak bytes to KB
    total_peak_kb = total_peak / 1024.0

    # compose multi-objective score
    time_score = max(0.0, 1000.0 - total_runtime)
    mem_score = max(0.0, 1000.0 - total_peak_kb)
    score = TIME_WEIGHT * time_score + MEM_WEIGHT * mem_score - sim_pen
    info = {
        'runtime': total_runtime,
        'peak_bytes': total_peak,
        'similarity': sim,
    }
    return score, info
