import multiprocessing as mp
import time
import traceback
from typing import Any, Dict, Tuple


def _worker(code: str, graph, source, conn):
    try:
        import tracemalloc

        ns: Dict[str, Any] = {}
        # measure memory with tracemalloc
        tracemalloc.start()
        start = time.perf_counter()
        exec(code, ns)
        if "dijkstra" in ns and callable(ns["dijkstra"]):
            out = ns["dijkstra"](graph, source)
            runtime = time.perf_counter() - start
            current, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            conn.send((True, out, runtime, peak, None))
        else:
            tracemalloc.stop()
            conn.send((False, None, None, 0, "No callable dijkstra() in code"))
    except Exception as e:
        tb = traceback.format_exc()
        try:
            import tracemalloc

            tracemalloc.stop()
        except Exception:
            pass
        conn.send((False, None, None, 0, tb))
    finally:
        conn.close()


def run_candidate(code: str, graph, source, timeout: float = 2.0) -> Tuple[bool, Any, float, int, str]:
    parent_conn, child_conn = mp.Pipe()
    p = mp.Process(target=_worker, args=(code, graph, source, child_conn))
    p.start()
    p.join(timeout)
    if p.is_alive():
        p.terminate()
        p.join()
        return False, None, float('inf'), 0, f"timeout after {timeout}s"
    if parent_conn.poll():
        ok, out, runtime, peak, err = parent_conn.recv()
        return ok, out, runtime or 0.0, peak or 0, err
    return False, None, float('inf'), 0, "no response"
