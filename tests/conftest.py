import shutil
import tempfile
from pathlib import Path

import pytest

from storm.mesh import spawn_mesh

collect_ignore = ["fixtures"]


@pytest.fixture
def temp_dir():
    d = tempfile.mkdtemp()
    yield Path(d)
    shutil.rmtree(d)


@pytest.fixture
def mesh_path(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=12, n_systems=3, seed=42)
    return path


@pytest.fixture
def small_mesh(temp_dir):
    path = temp_dir / "small"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    return path


@pytest.fixture
def star_mesh(temp_dir):
    """Create a star graph mesh for lightning tests."""
    path = temp_dir / "star"
    path.mkdir(parents=True, exist_ok=True)
    (path / ".storm").mkdir(exist_ok=True)
    import json
    meta = {
        "services": ["origin", "n1", "n2", "n3", "l1", "l2", "l3", "l4", "l5", "l6"],
        "positions": {
            "origin": [1, 1],
            "n1": [0, 1],
            "n2": [1, 0],
            "n3": [2, 1],
            "l1": [0, 0],
            "l2": [0, 2],
            "l3": [1, 2],
            "l4": [2, 0],
            "l5": [2, 2],
            "l6": [3, 1],
        },
        "graph": {
            "origin": ["n1", "n2", "n3"],
            "n1": ["l1", "l2"],
            "n2": ["l3", "l4"],
            "n3": ["l5", "l6"],
            "l1": [],
            "l2": [],
            "l3": [],
            "l4": [],
            "l5": [],
            "l6": [],
        },
        "systems": [
            {"kind": "lightning", "origin": "origin", "intensity": 0.8, "birth_time": 10}
        ],
        "seed": 42,
    }
    (path / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    return path


@pytest.fixture
def chain_mesh(temp_dir):
    """Create a linear chain mesh for surge tests."""
    path = temp_dir / "chain"
    path.mkdir(parents=True, exist_ok=True)
    (path / ".storm").mkdir(exist_ok=True)
    import json
    meta = {
        "services": ["svc_00", "svc_01", "svc_02", "svc_03"],
        "positions": {
            "svc_00": [0, 0],
            "svc_01": [1, 0],
            "svc_02": [2, 0],
            "svc_03": [3, 0],
        },
        "graph": {
            "svc_00": ["svc_01"],
            "svc_01": ["svc_02"],
            "svc_02": ["svc_03"],
            "svc_03": [],
        },
        "systems": [
            {"kind": "surge", "origin": "svc_00", "intensity": 0.5, "birth_time": 10}
        ],
        "seed": 42,
    }
    (path / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    return path


@pytest.fixture
def uniform_mesh(temp_dir):
    """Create a uniform mesh where all velocities are equal."""
    path = temp_dir / "uniform"
    path.mkdir(parents=True, exist_ok=True)
    (path / ".storm").mkdir(exist_ok=True)
    import json
    meta = {
        "services": ["svc_00", "svc_01", "svc_02", "svc_03"],
        "positions": {
            "svc_00": [0, 0],
            "svc_01": [1, 0],
            "svc_02": [0, 1],
            "svc_03": [1, 1],
        },
        "graph": {
            "svc_00": ["svc_01", "svc_02"],
            "svc_01": ["svc_00", "svc_03"],
            "svc_02": ["svc_00", "svc_03"],
            "svc_03": ["svc_01", "svc_02"],
        },
        "systems": [],
        "seed": 42,
    }
    (path / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    return path
