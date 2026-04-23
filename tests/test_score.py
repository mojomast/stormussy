from storm.mesh import save_actions, spawn_mesh
from storm.score import compute_score


def test_compute_score_empty(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    score = compute_score(path)
    assert score["final_score"] == 0
    assert score["detection_latency"] == 0.0


def test_compute_score_with_warn(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    actions = [
        {"action": "warn", "target": "svc_00", "time": 10, "success": True},
    ]
    save_actions(path, actions)
    score = compute_score(path)
    assert score["final_score"] > 0
    assert score["detection_latency"] == 10.0


def test_compute_score_with_deploy(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    actions = [
        {"action": "deploy", "target": "suppressor:svc_00", "time": 5, "success": True},
    ]
    save_actions(path, actions)
    score = compute_score(path)
    assert score["final_score"] == 500
    assert score["caches_preserved"] == 1


def test_compute_score_false_alarm_penalty(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    actions = [
        {"action": "warn", "target": "svc_00", "time": 100, "success": False},
    ]
    save_actions(path, actions)
    score = compute_score(path)
    assert score["final_score"] == 0  # 0 bonus, 0 penalty since time*10 > 1000


def test_compute_score_mixed_actions(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    actions = [
        {"action": "warn", "target": "svc_00", "time": 10, "success": True},
        {"action": "deploy", "target": "levee:svc_01", "time": 5, "success": True},
    ]
    save_actions(path, actions)
    score = compute_score(path)
    assert score["final_score"] > 500
    assert score["ooms_prevented"] == 1


def test_compute_score_negative_capped(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    actions = [
        {"action": "warn", "target": "svc_00", "time": 1, "success": False},
        {"action": "warn", "target": "svc_01", "time": 1, "success": False},
        {"action": "warn", "target": "svc_02", "time": 1, "success": False},
    ]
    save_actions(path, actions)
    score = compute_score(path)
    assert score["final_score"] >= 0


def test_compute_score_explicit_actions(temp_dir):
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    actions = [
        {"action": "warn", "target": "svc_00", "time": 10, "success": True},
    ]
    score = compute_score(path, actions)
    assert score["final_score"] > 0
