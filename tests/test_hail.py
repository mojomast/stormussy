import json
from pathlib import Path

from storm.hail import hail_monitor


def test_hail_monitor_no_system(temp_dir):
    from storm.mesh import spawn_mesh
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    # Change system to non-hail
    meta_path = path / ".storm" / "meta.json"
    meta = json.loads(meta_path.read_text())
    meta["systems"][0]["kind"] = "surge"
    meta_path.write_text(json.dumps(meta, indent=2))
    result = hail_monitor(path, meta["services"][0])
    assert result["size"] == "none"
    assert result["factor"] == 0
    assert result["damage"] == 0.0


def test_hail_monitor_pea():
    path = Path("/tmp/storm_hail_pea")
    path.mkdir(parents=True, exist_ok=True)
    (path / ".storm").mkdir(exist_ok=True)
    meta = {
        "services": ["cache"],
        "positions": {"cache": [0, 0]},
        "graph": {"cache": []},
        "systems": [
            {"kind": "hail", "origin": "cache", "intensity": 0.0, "birth_time": 10}
        ],
        "seed": 42,
    }
    (path / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    result = hail_monitor(path, "cache")
    assert result["size"] == "pea"
    assert result["factor"] == 2


def test_hail_monitor_marble():
    path = Path("/tmp/storm_hail_marble")
    path.mkdir(parents=True, exist_ok=True)
    (path / ".storm").mkdir(exist_ok=True)
    meta = {
        "services": ["cache"],
        "positions": {"cache": [0, 0]},
        "graph": {"cache": []},
        "systems": [
            {"kind": "hail", "origin": "cache", "intensity": 0.15, "birth_time": 10}
        ],
        "seed": 42,
    }
    (path / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    result = hail_monitor(path, "cache")
    assert result["size"] == "marble"
    assert result["factor"] >= 4


def test_hail_monitor_golf_ball():
    path = Path("/tmp/storm_hail_golf")
    path.mkdir(parents=True, exist_ok=True)
    (path / ".storm").mkdir(exist_ok=True)
    meta = {
        "services": ["cache"],
        "positions": {"cache": [0, 0]},
        "graph": {"cache": []},
        "systems": [
            {"kind": "hail", "origin": "cache", "intensity": 0.35, "birth_time": 10}
        ],
        "seed": 42,
    }
    (path / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    result = hail_monitor(path, "cache")
    assert result["size"] == "golf ball"
    assert result["factor"] >= 8


def test_hail_monitor_tennis_ball():
    path = Path("/tmp/storm_hail_tennis")
    path.mkdir(parents=True, exist_ok=True)
    (path / ".storm").mkdir(exist_ok=True)
    meta = {
        "services": ["cache"],
        "positions": {"cache": [0, 0]},
        "graph": {"cache": []},
        "systems": [
            {"kind": "hail", "origin": "cache", "intensity": 0.8, "birth_time": 10}
        ],
        "seed": 42,
    }
    (path / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    result = hail_monitor(path, "cache")
    assert result["size"] == "tennis ball"
    assert result["factor"] >= 16


def test_hail_monitor_baseball():
    path = Path("/tmp/storm_hail_baseball")
    path.mkdir(parents=True, exist_ok=True)
    (path / ".storm").mkdir(exist_ok=True)
    meta = {
        "services": ["cache"],
        "positions": {"cache": [0, 0]},
        "graph": {"cache": []},
        "systems": [
            {"kind": "hail", "origin": "cache", "intensity": 1.0, "birth_time": 10}
        ],
        "seed": 42,
    }
    (path / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    result = hail_monitor(path, "cache")
    assert result["size"] == "baseball"
    assert result["factor"] >= 20


def test_hail_monitor_damage_capped():
    path = Path("/tmp/storm_hail_damage")
    path.mkdir(parents=True, exist_ok=True)
    (path / ".storm").mkdir(exist_ok=True)
    meta = {
        "services": ["cache"],
        "positions": {"cache": [0, 0]},
        "graph": {"cache": []},
        "systems": [
            {"kind": "hail", "origin": "cache", "intensity": 1.0, "birth_time": 10}
        ],
        "seed": 42,
    }
    (path / ".storm" / "meta.json").write_text(json.dumps(meta, indent=2))
    result = hail_monitor(path, "cache")
    assert result["damage"] <= 100.0
