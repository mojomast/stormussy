"""Lightning strike & thunder propagation."""

from collections import deque
from pathlib import Path

from storm.mesh import load_meta


def lightning_map(mesh_path: Path, threshold_ms: float) -> list[dict[str, object]]:
    """Render a lightning map of latency spikes and thunder propagation."""
    meta = load_meta(mesh_path)
    services = meta["services"]
    graph = meta["graph"]
    strikes = []
    # Synthetic latency spikes for lightning systems
    for sys in meta["systems"]:
        if sys["kind"] == "lightning":
            latency = threshold_ms + sys["intensity"] * 800
            # Thunder radius = BFS to 2 hops
            thunder = set()
            queue = deque([(sys["origin"], 0)])
            visited = {sys["origin"]}
            while queue:
                svc, dist = queue.popleft()
                if dist >= 2:
                    continue
                for nb in graph.get(svc, []):
                    if nb not in visited:
                        visited.add(nb)
                        thunder.add(nb)
                        queue.append((nb, dist + 1))
            strikes.append({
                "service": sys["origin"],
                "latency_ms": round(latency, 1),
                "thunder_radius": len(thunder),
                "thunder_services": sorted(list(thunder)),
            })
    return strikes
