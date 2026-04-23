import json

from storm.mesh import append_action, load_actions, load_meta, save_actions, spawn_mesh


def test_spawn_mesh_creates_files(temp_dir):
    path = temp_dir / "mesh"
    meta = spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    assert (path / ".storm" / "meta.json").exists()
    assert len(meta["services"]) == 4


def test_spawn_mesh_services_count(temp_dir):
    path = temp_dir / "mesh"
    meta = spawn_mesh(path, n_services=9, n_systems=2, seed=42)
    assert len(meta["services"]) == 9


def test_spawn_mesh_systems_count(temp_dir):
    path = temp_dir / "mesh"
    meta = spawn_mesh(path, n_services=9, n_systems=2, seed=42)
    assert len(meta["systems"]) == 2


def test_spawn_mesh_positions(temp_dir):
    path = temp_dir / "mesh"
    meta = spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    assert len(meta["positions"]) == 4
    for s in meta["services"]:
        assert s in meta["positions"]
        assert len(meta["positions"][s]) == 2


def test_spawn_mesh_graph(temp_dir):
    path = temp_dir / "mesh"
    meta = spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    assert len(meta["graph"]) == 4
    for s in meta["services"]:
        assert s in meta["graph"]
        assert 1 <= len(meta["graph"][s]) <= 3


def test_spawn_mesh_seed_reproducibility(temp_dir):
    path1 = temp_dir / "mesh1"
    path2 = temp_dir / "mesh2"
    meta1 = spawn_mesh(path1, n_services=12, n_systems=3, seed=42)
    meta2 = spawn_mesh(path2, n_services=12, n_systems=3, seed=42)
    assert meta1["services"] == meta2["services"]
    assert meta1["systems"] == meta2["systems"]


def test_spawn_mesh_no_seed(temp_dir):
    path = temp_dir / "mesh"
    meta = spawn_mesh(path, n_services=4, n_systems=1, seed=None)
    assert len(meta["services"]) == 4


def test_load_meta(mesh_path):
    meta = load_meta(mesh_path)
    assert "services" in meta
    assert "systems" in meta
    assert "graph" in meta
    assert "positions" in meta


def test_save_and_load_actions(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    actions = [{"action": "warn", "target": "svc_00", "time": 10, "success": True}]
    save_actions(path, actions)
    loaded = load_actions(path)
    assert loaded == actions


def test_load_actions_empty(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    loaded = load_actions(path)
    assert loaded == []


def test_append_action(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    append_action(path, {"action": "deploy", "target": "svc_00", "time": 5, "success": True})
    append_action(path, {"action": "warn", "target": "svc_01", "time": 10, "success": False})
    actions = load_actions(path)
    assert len(actions) == 2
    assert actions[0]["action"] == "deploy"
    assert actions[1]["action"] == "warn"


def test_meta_json_validity(mesh_path):
    text = (mesh_path / ".storm" / "meta.json").read_text()
    data = json.loads(text)
    assert isinstance(data, dict)
    assert isinstance(data["services"], list)
