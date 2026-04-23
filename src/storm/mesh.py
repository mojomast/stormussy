"""Mesh spawn & weather system genesis."""

import json
import math
import random
from pathlib import Path
from typing import Any


def spawn_mesh(output: Path, n_services: int, n_systems: int, seed: int | None) -> dict[str, Any]:
    """Procedurally generate a service mesh with active weather systems."""
    if seed is not None:
        random.seed(seed)
    output.mkdir(parents=True, exist_ok=True)
    (output / ".storm").mkdir(exist_ok=True)

    # Arrange services on a grid
    side = math.ceil(math.sqrt(n_services))
    positions = [(x, y) for y in range(side) for x in range(side)][:n_services]
    services = [f"svc_{i:02d}" for i in range(n_services)]
    pos_map = {s: p for s, p in zip(services, positions)}

    # Build random topology graph (DAG-ish with occasional cycles)
    graph: dict[str, list[str]] = {}
    for i, s in enumerate(services):
        candidates = services[:i] + services[i + 1:]
        k = random.randint(1, min(3, len(candidates)))
        graph[s] = random.sample(candidates, k=k)

    # Inject weather systems
    systems = []
    for _ in range(n_systems):
        kind = random.choice(["supercell", "tornado", "hail", "lightning", "surge"])
        origin = random.choice(services)
        intensity = random.uniform(0.5, 1.0)
        systems.append({
            "kind": kind,
            "origin": origin,
            "intensity": intensity,
            "birth_time": random.randint(5, 60),
        })

    meta = {
        "services": services,
        "positions": {k: list(v) for k, v in pos_map.items()},
        "graph": graph,
        "systems": systems,
        "seed": seed,
    }
    (output / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    return meta


def load_meta(mesh_path: Path) -> dict[str, Any]:
    """Load mesh metadata from disk."""
    meta_path = mesh_path / ".storm" / "meta.json"
    return json.loads(meta_path.read_text())


def save_actions(mesh_path: Path, actions: list[dict[str, Any]]) -> None:
    """Save actions log to disk."""
    actions_path = mesh_path / ".storm" / "actions.json"
    actions_path.write_text(json.dumps(actions, indent=2))


def load_actions(mesh_path: Path) -> list[dict[str, Any]]:
    """Load actions log from disk."""
    actions_path = mesh_path / ".storm" / "actions.json"
    if not actions_path.exists():
        return []
    return json.loads(actions_path.read_text())


def append_action(mesh_path: Path, action: dict[str, Any]) -> None:
    """Append a single action to the log."""
    actions = load_actions(mesh_path)
    actions.append(action)
    save_actions(mesh_path, actions)
