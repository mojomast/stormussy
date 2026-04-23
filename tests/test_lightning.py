from storm.lightning import lightning_map


def test_lightning_map_empty(temp_dir):
    from storm.mesh import spawn_mesh
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=1, seed=1)
    import json
    meta_path = path / ".storm" / "meta.json"
    meta = json.loads(meta_path.read_text())
    meta["systems"][0]["kind"] = "surge"
    meta_path.write_text(json.dumps(meta, indent=2))
    strikes = lightning_map(path, 200.0)
    assert strikes == []


def test_lightning_map_strike(star_mesh):
    strikes = lightning_map(star_mesh, 200.0)
    assert len(strikes) == 1
    assert strikes[0]["service"] == "origin"
    assert strikes[0]["latency_ms"] > 200.0


def test_lightning_map_thunder_radius(star_mesh):
    """On a star graph where origin connects to 3 neighbors and each neighbor
    connects to 2 leaves, a lightning strike at origin must produce a thunder
    radius of exactly 9 (3 neighbors + 6 leaves)."""
    strikes = lightning_map(star_mesh, 200.0)
    assert strikes[0]["thunder_radius"] == 9


def test_lightning_map_thunder_services(star_mesh):
    strikes = lightning_map(star_mesh, 200.0)
    thunder = strikes[0]["thunder_services"]
    assert len(thunder) == 9
    assert "origin" not in thunder


def test_lightning_map_latency_rounding(star_mesh):
    strikes = lightning_map(star_mesh, 200.0)
    assert isinstance(strikes[0]["latency_ms"], float)


def test_lightning_map_no_origin_in_thunder(star_mesh):
    strikes = lightning_map(star_mesh, 200.0)
    assert "origin" not in strikes[0]["thunder_services"]
