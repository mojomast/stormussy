"""Hail core & retry-storm simulation."""

from pathlib import Path

from storm.mesh import load_meta


def hail_monitor(mesh_path: Path, cache_service: str) -> dict[str, object]:
    """Monitor hail core on a cache service."""
    meta = load_meta(mesh_path)
    # Synthetic retry burst centered on cache_service
    systems = [
        s
        for s in meta["systems"]
        if s["kind"] == "hail" and s["origin"] == cache_service
    ]
    if not systems:
        return {"size": "none", "factor": 0, "damage": 0.0}
    sys = systems[0]
    factor = int(2 + sys["intensity"] * 18)  # 2–20 duplication factor
    # Size thresholds: pea(2), marble(4), golf ball(8), tennis ball(16), baseball(20)
    size = "pea"
    if factor >= 4:
        size = "marble"
    if factor >= 8:
        size = "golf ball"
    if factor >= 16:
        size = "tennis ball"
    if factor >= 20:
        size = "baseball"
    damage = min(100.0, factor * 3.5)
    return {"size": size, "factor": factor, "damage": damage}
