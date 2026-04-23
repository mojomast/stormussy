import json

from storm.track import tornado_track, track_service


def test_tornado_track_basic():
    graph = {
        "a": ["b", "c"],
        "b": ["d"],
        "c": [],
        "d": [],
    }
    results = tornado_track(graph, "a", lookahead=5)
    assert len(results) > 0
    assert results[0][1] == "a"


def test_tornado_track_order():
    """On a DAG with a known path of length 4, tornado_track must return
    exactly the path sequence in order."""
    graph = {
        "a": ["b"],
        "b": ["c"],
        "c": ["d"],
        "d": [],
    }
    results = tornado_track(graph, "a", lookahead=5)
    services = [r[1] for r in results]
    assert services == ["a", "b", "c", "d"]


def test_tornado_track_ef_increases():
    """The EF rating must increase monotonically with hop depth
    when intensity is held constant."""
    graph = {
        "a": ["b"],
        "b": ["c"],
        "c": ["d"],
        "d": ["e"],
        "e": [],
    }
    results = tornado_track(graph, "a", lookahead=5)
    ef_values = [int(r[3].split("-")[1]) for r in results]
    for i in range(1, len(ef_values)):
        assert ef_values[i] >= ef_values[i - 1]


def test_tornado_track_lookahead():
    graph = {
        "a": ["b"],
        "b": ["c"],
        "c": ["d"],
        "d": ["e"],
        "e": ["f"],
        "f": [],
    }
    results = tornado_track(graph, "a", lookahead=3)
    assert len(results) <= 4  # hop 0 + 3 more


def test_tornado_track_avoids_cycles():
    graph = {
        "a": ["b"],
        "b": ["c"],
        "c": ["a"],
    }
    results = tornado_track(graph, "a", lookahead=5)
    services = [r[1] for r in results]
    assert services == ["a", "b", "c"]


def test_tornado_track_funnel_width():
    graph = {
        "a": ["b", "c", "d"],
        "b": [],
        "c": [],
        "d": [],
    }
    results = tornado_track(graph, "a", lookahead=5)
    assert results[0][2] == 3


def test_track_service(mesh_path):
    results = track_service(mesh_path, "svc_00", lookahead=3)
    assert len(results) > 0
    assert results[0][1] == "svc_00"


def test_track_service_returns_tuple_format(mesh_path):
    results = track_service(mesh_path, "svc_00", lookahead=2)
    for r in results:
        assert len(r) == 5
        assert isinstance(r[0], int)
        assert isinstance(r[1], str)
        assert isinstance(r[2], int)
        assert isinstance(r[3], str)
        assert isinstance(r[4], str)
