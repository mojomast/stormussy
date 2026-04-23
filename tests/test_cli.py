import json
import subprocess
import sys
from pathlib import Path

import pytest

from storm.cli import main

PYTHON = sys.executable


def run_cli(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    cmd = [PYTHON, "-m", "storm"] + args
    env = {"PYTHONPATH": str(Path(__file__).parent.parent / "src")}
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, env=env)


class TestSpawn:
    def test_spawn_default(self, temp_dir):
        result = run_cli(["spawn", "--output", str(temp_dir / "mesh")], cwd=temp_dir)
        assert result.returncode == 0
        assert (temp_dir / "mesh" / ".storm" / "meta.json").exists()

    def test_spawn_json(self, temp_dir):
        result = run_cli(["spawn", "--output", str(temp_dir / "mesh"), "--json"], cwd=temp_dir)
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert "services" in data

    def test_spawn_custom_params(self, temp_dir):
        result = run_cli(
            ["spawn", "--services", "9", "--systems", "5", "--seed", "7", "--output", str(temp_dir / "mesh")],
            cwd=temp_dir,
        )
        assert result.returncode == 0
        meta = json.loads((temp_dir / "mesh" / ".storm" / "meta.json").read_text())
        assert len(meta["services"]) == 9
        assert len(meta["systems"]) == 5
        assert meta["seed"] == 7


class TestDoppler:
    def test_doppler_sweep(self, mesh_path):
        result = run_cli(["doppler", "--sweep", "--mesh", str(mesh_path)])
        assert result.returncode == 0
        assert "Service" in result.stdout or result.stdout == ""

    def test_doppler_json(self, mesh_path):
        result = run_cli(["doppler", "--sweep", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert isinstance(data, list)
        assert len(data) == 12

    def test_doppler_json_valid_fields(self, mesh_path):
        result = run_cli(["doppler", "--sweep", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        for item in data:
            assert "service" in item
            assert "inbound" in item
            assert "outbound" in item
            assert "vorticity" in item
            assert "verdict" in item


class TestScan:
    def test_scan_mesocyclone(self, mesh_path):
        result = run_cli(["scan", "--mode", "mesocyclone", "--service", "svc_00", "--mesh", str(mesh_path)])
        assert result.returncode == 0
        assert "rotational shear" in result.stdout

    def test_scan_json(self, mesh_path):
        result = run_cli(["scan", "--mode", "mesocyclone", "--service", "svc_00", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert "shear" in data
        assert "depth" in data


class TestTrack:
    def test_track_basic(self, mesh_path):
        result = run_cli(["track", "--service", "svc_00", "--mesh", str(mesh_path)])
        assert result.returncode == 0
        assert "svc_00" in result.stdout

    def test_track_json(self, mesh_path):
        result = run_cli(["track", "--service", "svc_00", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert isinstance(data, list)
        if data:
            assert "hop" in data[0]
            assert "service" in data[0]


class TestWarn:
    def test_warn_basic(self, mesh_path):
        result = run_cli(["warn", "--services", "svc_00,svc_01", "--type", "tornado", "--mesh", str(mesh_path)])
        assert result.returncode == 0

    def test_warn_json(self, mesh_path):
        result = run_cli(["warn", "--services", "svc_00", "--type", "tornado", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["services"] == ["svc_00"]
        assert data["type"] == "tornado"


class TestHail:
    def test_hail_basic(self, mesh_path):
        result = run_cli(["hail", "--cache", "svc_00", "--mesh", str(mesh_path)])
        assert result.returncode == 0

    def test_hail_json(self, mesh_path):
        result = run_cli(["hail", "--cache", "svc_00", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert "size" in data
        assert "factor" in data
        assert "damage" in data


class TestLightning:
    def test_lightning_basic(self, mesh_path):
        result = run_cli(["lightning", "--grid", "--mesh", str(mesh_path)])
        assert result.returncode == 0

    def test_lightning_json(self, mesh_path):
        result = run_cli(["lightning", "--grid", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert isinstance(data, list)

    def test_lightning_threshold(self, mesh_path):
        result = run_cli(["lightning", "--grid", "--mesh", str(mesh_path), "--threshold", "100"])
        assert result.returncode == 0


class TestSurge:
    def test_surge_basic(self, mesh_path):
        result = run_cli(["surge", "--origin", "svc_00", "--duration", "5", "--mesh", str(mesh_path)])
        assert result.returncode == 0

    def test_surge_json(self, mesh_path):
        result = run_cli(["surge", "--origin", "svc_00", "--duration", "5", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert "origin" in data
        assert "final_water" in data
        assert "inundation" in data


class TestDeploy:
    def test_deploy_suppressor(self, mesh_path):
        result = run_cli(["deploy", "--type", "suppressor", "--service", "svc_00", "--mesh", str(mesh_path)])
        assert result.returncode == 0

    def test_deploy_levee(self, mesh_path):
        result = run_cli(["deploy", "--type", "levee", "--service", "svc_00", "--limit", "512mb", "--mesh", str(mesh_path)])
        assert result.returncode == 0

    def test_deploy_rod(self, mesh_path):
        result = run_cli(["deploy", "--type", "rod", "--service", "svc_00", "--mesh", str(mesh_path)])
        assert result.returncode == 0

    def test_deploy_probe(self, mesh_path):
        result = run_cli(["deploy", "--type", "probe", "--service", "svc_00", "--mesh", str(mesh_path)])
        assert result.returncode == 0

    def test_deploy_json(self, mesh_path):
        result = run_cli(["deploy", "--type", "suppressor", "--service", "svc_00", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["type"] == "suppressor"
        assert data["service"] == "svc_00"


class TestVerdict:
    def test_verdict_basic(self, mesh_path):
        result = run_cli(["verdict", "--mesh", str(mesh_path)])
        assert result.returncode == 0

    def test_verdict_json(self, mesh_path):
        result = run_cli(["verdict", "--mesh", str(mesh_path), "--json"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert "score" in data
        assert "systems" in data


class TestCliMain:
    def test_main_no_args(self):
        result = run_cli([])
        assert result.returncode == 0
        assert "usage:" in result.stdout.lower() or "Available commands" in result.stdout

    def test_main_help(self):
        result = run_cli(["--help"])
        assert result.returncode == 0
        assert "storm" in result.stdout.lower()

    def test_main_invalid_command(self):
        result = run_cli(["notacommand"])
        # argparse exits with 2 for invalid command
        assert result.returncode == 2


class TestPerformance:
    def test_performance_baseline(self, temp_dir):
        """A 12-service mesh with 5 active weather systems must complete
        a full Doppler sweep, tornado track, hail monitor, lightning map,
        and 120-second surge simulation in under 1 second."""
        import time
        path = temp_dir / "perf"
        run_cli(["spawn", "--services", "12", "--systems", "5", "--seed", "42", "--output", str(path)])
        start = time.perf_counter()
        run_cli(["doppler", "--sweep", "--mesh", str(path), "--json"])
        run_cli(["track", "--service", "svc_00", "--mesh", str(path), "--json"])
        run_cli(["hail", "--cache", "svc_00", "--mesh", str(path), "--json"])
        run_cli(["lightning", "--grid", "--mesh", str(path), "--json"])
        run_cli(["surge", "--origin", "svc_00", "--duration", "120", "--mesh", str(path), "--json"])
        elapsed = time.perf_counter() - start
        assert elapsed < 1.0
