"""Doppler velocity couplets & vorticity."""

from pathlib import Path

from storm.mesh import load_meta


def compute_velocities(graph: dict[str, list[str]], health: dict[str, float], service: str) -> tuple[float, float]:
    """Return inbound and outbound velocities for a service.

    health: dict[service, float] where 1.0 = healthy, 0.0 = failed.
    """
    inbound = sum(1.0 for callers in graph.values() if service in callers)
    outbound = float(len(graph.get(service, [])))
    # Scale by inverse health: failing services emit higher outbound velocity
    outbound = outbound * (2.0 - health.get(service, 1.0))
    return inbound, outbound


def compute_vorticity(
    velocities: dict[str, tuple[float, float]],
    positions: dict[str, tuple[int, int]],
    service: str,
) -> float:
    """Compute rotational vorticity by comparing neighbor velocity couplets.

    velocities: dict[service, (inbound, outbound)]
    positions: dict[service, (x, y)]
    """
    sx, sy = positions[service]
    neighbors = [
        s
        for s, (x, y) in positions.items()
        if abs(x - sx) <= 1 and abs(y - sy) <= 1 and s != service
    ]
    if len(neighbors) < 2:
        return 0.0

    # Find adjacent pair with maximal velocity difference (couplet)
    max_couplet = 0.0
    for i, a in enumerate(neighbors):
        for b in neighbors[i + 1:]:
            ax, ay = positions[a]
            bx, by = positions[b]
            # Only count orthogonal neighbors as "adjacent"
            if not (
                (abs(ax - bx) == 1 and ay == by)
                or (ax == bx and abs(ay - by) == 1)
            ):
                continue
            va = velocities[a][1] - velocities[a][0]  # net outbound
            vb = velocities[b][1] - velocities[b][0]  # net outbound
            couplet = abs(va - vb)
            if couplet > max_couplet:
                max_couplet = couplet
    return max_couplet / (len(neighbors) + 1e-6)


def doppler_sweep(mesh_path: Path) -> tuple[dict[str, tuple[float, float]], dict[str, float]]:
    """Run a Doppler sweep over the mesh."""
    meta = load_meta(mesh_path)
    services = meta["services"]
    positions = {k: tuple(v) for k, v in meta["positions"].items()}
    graph = meta["graph"]
    # Synthetic health degrades over time for systems
    health = {s: 1.0 for s in services}
    for sys in meta["systems"]:
        if sys["kind"] in ("supercell", "tornado"):
            health[sys["origin"]] -= sys["intensity"] * 0.5

    velocities = {s: compute_velocities(graph, health, s) for s in services}
    vorticity = {s: compute_vorticity(velocities, positions, s) for s in services}
    return velocities, vorticity
