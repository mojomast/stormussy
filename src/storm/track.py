"""Tornado track & condensation funnel."""

import random
from collections import deque
from pathlib import Path

from storm.mesh import load_meta


def tornado_track(
    graph: dict[str, list[str]], origin: str, lookahead: int = 5
) -> list[tuple[int, str, int, str, str]]:
    """Trace the cascade path from origin through the call graph.

    Returns list of (hop, service, funnel_width, ef_rating, eta_seconds).
    """
    visited = {origin}
    queue = deque([(origin, 0)])
    results = []
    while queue and len(results) < lookahead + 1:
        svc, hop = queue.popleft()
        downstream = [d for d in graph.get(svc, []) if d not in visited]
        funnel_width = len(downstream)
        # EF rating from synthetic intensity and width
        ef = min(5, max(0, int(funnel_width * 0.7 + hop * 0.4)))
        eta = hop * 12 + random.randint(0, 5)
        results.append((hop, svc, funnel_width, f"EF-{ef}", f"{eta} s"))
        for d in downstream:
            visited.add(d)
            queue.append((d, hop + 1))
    return results


def track_service(mesh_path: Path, service: str, lookahead: int = 5) -> list[tuple[int, str, int, str, str]]:
    """Track tornado path from a specific service."""
    meta = load_meta(mesh_path)
    return tornado_track(meta["graph"], service, lookahead)
