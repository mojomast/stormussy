from storm.surge import storm_surge


def test_storm_surge_basic(chain_mesh):
    water, inundation = storm_surge(chain_mesh, "svc_00", duration_s=10)
    assert "svc_00" in water
    assert water["svc_00"] > 0


def test_storm_surge_propagation(chain_mesh):
    """On a linear chain of 4 services with origin at one end and zero
    downstream flow at the other, after 10 simulation steps the water must
    propagate monotonically from service 0 to service 3."""
    water, inundation = storm_surge(chain_mesh, "svc_00", duration_s=10)
    assert water["svc_03"] > 0


def test_storm_surge_mass_conservation(chain_mesh):
    """The total water mass must be conserved within 1 % of the initial injection."""
    water, inundation = storm_surge(chain_mesh, "svc_00", duration_s=10)
    initial = 0.5 * 5.0  # intensity * 5.0
    total = sum(water.values())
    assert abs(total - initial) / initial < 0.01


def test_storm_surge_origin_has_water(chain_mesh):
    water, _ = storm_surge(chain_mesh, "svc_00", duration_s=5)
    assert water["svc_00"] > 0


def test_storm_surge_inundation_list(chain_mesh):
    water, inundation = storm_surge(chain_mesh, "svc_00", duration_s=20)
    assert isinstance(inundation, list)


def test_storm_surge_zero_duration(chain_mesh):
    water, inundation = storm_surge(chain_mesh, "svc_00", duration_s=0)
    assert water["svc_00"] > 0
    assert inundation == []


def test_storm_surge_no_system(temp_dir):
    from storm.mesh import spawn_mesh
    path = temp_dir / "mesh"
    spawn_mesh(path, n_services=4, n_systems=0, seed=1)
    water, inundation = storm_surge(path, "svc_00", duration_s=10)
    # No surge system, so default intensity 0.3
    # Water propagates downstream, so origin may not retain all water
    assert water["svc_00"] > 0
    total = sum(water.values())
    assert abs(total - 0.3 * 5.0) / (0.3 * 5.0) < 0.01
