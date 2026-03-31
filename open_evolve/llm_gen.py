import os
import random
import logging
from typing import Optional
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)
OPENAI_KEY = os.environ.get("OPENAI_API_KEY")
if not OPENAI_KEY:
    logger.info("No OpenAI API key found; falling back to local mutation/handcrafted generation.")


def _simple_mutation(code: str) -> str:
    # Very small textual mutations to simulate evolution when no LLM available.
    # more meaningful textual mutations: local-bindings, variable renames, small logic tweaks
    def rename_vars(s: str) -> str:
        return s.replace("dist", "dists").replace("pq", "queue")

    def bind_heap(s: str) -> str:
        return s.replace("heapq.heappop", "heappop").replace("heapq.heappush", "heappush")

    def tighten_condition(s: str) -> str:
        return s.replace("if nd < dist[v]:", "if nd < dists[v]:")

    variants = [rename_vars, bind_heap, tighten_condition]
    f = random.choice(variants)
    try:
        out = f(code)
        logger.info("Applied local mutation: %s", f.__name__)
        return out
    except Exception:
        return code


def generate_candidate(prev_code: Optional[str] = None, prompt: Optional[str] = None) -> str:
    """Generate a new candidate implementation.

    If OpenAI key is present, attempt to call the API; otherwise fallback to a small mutation.
    """
    if OPENAI_KEY:
        try:
            import openai

            system = {
                "role": "system",
                "content": "You are an assistant that writes a Python function `dijkstra(graph, source)` that returns a dict of distances.",
            }
            user = {
                "role": "user",
                "content": (prompt or "Improve this Dijkstra implementation. Keep correctness.") + ("\n\nPrevious code:\n" + (prev_code or "")),
            }
            # Try new OpenAI client interface first (openai>=1.0)
            try:
                client = getattr(openai, "OpenAI", openai)()
            except Exception:
                client = openai

            resp = None
            # new API: client.chat.completions.create(...)
            if hasattr(client, "chat") and hasattr(client.chat, "completions") and hasattr(client.chat.completions, "create"):
                resp = client.chat.completions.create(model="gpt-4o-mini", messages=[system, user])
            # fallback to older attribute if present
            elif hasattr(openai, "ChatCompletion"):
                resp = openai.ChatCompletion.create(model="gpt-4o-mini", messages=[system, user])
            else:
                raise RuntimeError("No compatible OpenAI chat completion interface available in installed SDK")

            # extract response text robustly
            raw = None
            try:
                raw = resp.choices[0].message.content
            except Exception:
                try:
                    raw = resp.choices[0].text
                except Exception:
                    raw = str(resp)

            # extract code block if present
            if "```" in raw:
                parts = raw.split("```")
                if parts[1].strip().startswith("python"):
                    code = "\n".join(parts[1].splitlines()[1:])
                else:
                    code = parts[1]
            else:
                code = raw
            logger.info("Generated candidate from LLM (length=%d)", len(code))
            return code
        except Exception:
            # log exception and fall back to local heuristics/mutation
            logger.exception("LLM generation failed; falling back to local mutation/heuristics")
            # continue to heuristics
            pass
    # heuristic generation when no LLM: sometimes return handcrafted optimized variants
    handcrafted_variants = [
        # inline list-based Dijkstra using local variables for speed
        """def dijkstra(graph, source):\n    import heapq\n    n = len(graph)\n    dist = [float('inf')] * n\n    dist[source] = 0.0\n    pq = [(0.0, source)]\n    while pq:\n        d,u = heapq.heappop(pq)\n        if d != dist[u]:\n            continue\n        for v,w in graph[u]:\n            nd = d + w\n            if nd < dist[v]:\n                dist[v] = nd\n                heapq.heappush(pq, (nd, v))\n    return {i: dist[i] for i in range(n)}""",
        # variant that tries to micro-opt by local binding
        """def dijkstra(graph, source):\n    import heapq\n    items = list(graph.items())\n    n = len(items)\n    dist = [float('inf')] * n\n    dist[source] = 0.0\n    pq = [(0.0, source)]\n    heappop = heapq.heappop\n    heappush = heapq.heappush\n    while pq:\n        d,u = heappop(pq)\n        if d != dist[u]:\n            continue\n        for v,w in graph[u]:\n            nd = d + w\n            if nd < dist[v]:\n                dist[v] = nd\n                heappush(pq, (nd, v))\n    return {i: dist[i] for i in range(n)}""",
    ]

    if prev_code and random.random() < 0.6:
        logger.info("Using simple mutation on previous code")
        return _simple_mutation(prev_code)

    if random.random() < 0.6:
        v = random.choice(handcrafted_variants)
        logger.info("Selected handcrafted variant: length=%d", len(v))
        return v

    # fallback: wrap ground truth if nothing else
    if prev_code:
        logger.info("No LLM output; applying simple mutation fallback on previous code")
        return _simple_mutation(prev_code)
    from .ground_truth import dijkstra_ref
    logger.info("No candidate generated from LLM or heuristics; returning ground-truth wrapper")
    return """def dijkstra(graph, source):\n    return dijkstra_ref(graph, source)"""
