"""Storm surge shallow-water simulation."""

from pathlib import Path

from storm.mesh import load_meta


def storm_surge(
    mesh_path: Path, origin: str, duration_s: int
) -> tuple[dict[str, float], list[tuple[int, list[str]]]]:
    """Run a storm surge simulation from a leaky service.

    Returns (final_water_depths, inundation_log).
    """
    meta = load_meta(mesh_path)
    positions = {k: tuple(v) for k, v in meta["positions"].items()}
    services = meta["services"]
    graph = meta["graph"]

    # Bathymetry: available memory (synthetic, 1024 MB base)
    bathy = {s: 1024.0 for s in services}
    # Water depth: allocation rate, starts at origin
    water = {s: 0.0 for s in services}
    systems = [
        s
        for s in meta["systems"]
        if s["kind"] == "surge" and s["origin"] == origin
    ]
    intensity = systems[0]["intensity"] if systems else 0.3
    water[origin] = intensity * 5.0  # GB/s

    # Simple explicit shallow-water steps
    inundation = []
    for t in range(duration_s):
        new_water = dict(water)
        for s in services:
            if water[s] <= 0:
                continue
            # Flow to downstream neighbors
            downstream = graph.get(s, [])
            if not downstream:
                continue
            flow_per_neighbor = water[s] * 0.15 / len(downstream)
            for d in downstream:
                new_water[d] += flow_per_neighbor
                new_water[s] -= flow_per_neighbor
        water = new_water
        # Inundation: services where water > bathy
        flooded = [s for s in services if water[s] > bathy[s] * 0.8]
        if flooded:
            inundation.append((t, sorted(flooded)))
    return water, inundation
