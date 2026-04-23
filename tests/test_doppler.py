from storm.doppler import compute_velocities, compute_vorticity, doppler_sweep


def test_compute_velocities_basic():
    graph = {"a": ["b", "c"], "b": ["c"], "c": []}
    health = {"a": 1.0, "b": 1.0, "c": 1.0}
    inbound, outbound = compute_velocities(graph, health, "a")
    assert inbound == 0.0
    assert outbound == 2.0


def test_compute_velocities_inbound():
    graph = {"a": ["b"], "b": ["a"], "c": ["a"]}
    health = {"a": 1.0, "b": 1.0, "c": 1.0}
    inbound, outbound = compute_velocities(graph, health, "a")
    assert inbound == 2.0  # b and c call a
    assert outbound == 1.0


def test_compute_velocities_unhealthy():
    graph = {"a": ["b", "c"]}
    health = {"a": 0.5}
    _, outbound = compute_velocities(graph, health, "a")
    assert outbound == 2.0 * 1.5


def test_compute_vorticity_uniform_mesh(uniform_mesh):
    from storm.mesh import load_meta
    meta = load_meta(uniform_mesh)
    from storm.doppler import compute_velocities
    health = {s: 1.0 for s in meta["services"]}
    velocities = {s: compute_velocities(meta["graph"], health, s) for s in meta["services"]}
    positions = {k: tuple(v) for k, v in meta["positions"].items()}
    for s in meta["services"]:
        v = compute_vorticity(velocities, positions, s)
        assert v < 0.1


def test_compute_vorticity_couplet(mesh_path):
    from storm.mesh import load_meta
    meta = load_meta(mesh_path)
    from storm.doppler import compute_velocities
    health = {s: 1.0 for s in meta["services"]}
    velocities = {s: compute_velocities(meta["graph"], health, s) for s in meta["services"]}
    positions = {k: tuple(v) for k, v in meta["positions"].items()}
    # Just verify it computes without error
    for s in meta["services"]:
        v = compute_vorticity(velocities, positions, s)
        assert isinstance(v, float)
        assert v >= 0.0


def test_doppler_sweep(mesh_path):
    velocities, vorticity = doppler_sweep(mesh_path)
    assert len(velocities) == 12
    assert len(vorticity) == 12
    for s in velocities:
        assert len(velocities[s]) == 2
        assert vorticity[s] >= 0.0


def test_doppler_sweep_services_consistent(mesh_path):
    velocities, vorticity = doppler_sweep(mesh_path)
    assert set(velocities.keys()) == set(vorticity.keys())


def test_compute_velocities_empty_graph():
    graph = {"a": []}
    health = {"a": 1.0}
    inbound, outbound = compute_velocities(graph, health, "a")
    assert inbound == 0.0
    assert outbound == 0.0


def test_compute_vorticity_no_neighbors():
    velocities = {"a": (0.0, 0.0)}
    positions = {"a": (0, 0)}
    v = compute_vorticity(velocities, positions, "a")
    assert v == 0.0


def test_compute_vorticity_single_neighbor():
    velocities = {"a": (0.0, 0.0), "b": (1.0, 1.0)}
    positions = {"a": (0, 0), "b": (1, 0)}
    v = compute_vorticity(velocities, positions, "a")
    assert v == 0.0


def test_compute_vorticity_high_couplet():
    """On a synthetic mesh where svc_a has outbound 10 and inbound 0,
    and its orthogonal neighbor svc_b has outbound 0 and inbound 10,
    compute_vorticity must return a value > 2.0."""
    velocities = {
        "center": (0.0, 0.0),
        "a": (0.0, 10.0),
        "b": (10.0, 0.0),
    }
    positions = {
        "center": (1, 1),
        "a": (0, 1),
        "b": (0, 0),
    }
    v = compute_vorticity(velocities, positions, "center")
    assert v > 2.0
