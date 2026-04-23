# Storm — Severe Weather Meteorology for Distributed Systems Failure Simulation

Storm is a terminal simulation game where severe-weather meteorology is the formalism for understanding distributed-systems failures. The player is a storm chaser embedded in a procedurally generated service mesh. Each weather phenomenon maps to a failure mode with rigorous meteorological semantics.

## Overview

- **Supercells & Mesocyclones** → Persistent rotating failure patterns (feedback loops)
- **Tornadoes** → Cascading failures with propagation paths (EF-rated)
- **Hail** → Burst retry traffic damaging cache layers (size-classified)
- **Lightning** → Sudden latency spikes with thunder propagation
- **Storm Surge** → Memory-pressure flooding via shallow-water simulation
- **Doppler Radar** → Monitoring tool showing velocity couplets and vorticity

## Installation

```bash
cd ~/builds/storm
pip install -e .
```

No external dependencies are required — Storm uses only the Python standard library.

## Usage Examples

### Spawn a mesh

```bash
storm spawn --services 12 --systems 3 --seed 42 --output mesh/
```

### Doppler sweep

```bash
storm doppler --sweep --mesh mesh/
```

### Scan a service for mesocyclone rotation

```bash
storm scan --mode mesocyclone --service svc_00 --threshold 1.5 --mesh mesh/
```

### Track a tornado cascade

```bash
storm track --service svc_00 --lookahead 5 --mesh mesh/
```

### Issue warnings

```bash
storm warn --services svc_01,svc_02 --type tornado --mesh mesh/
```

### Monitor hail

```bash
storm hail --cache svc_00 --mesh mesh/
```

### Lightning map

```bash
storm lightning --grid --mesh mesh/ --threshold 200
```

### Storm surge simulation

```bash
storm surge --origin svc_00 --duration 120 --mesh mesh/
```

### Deploy mitigations

```bash
storm deploy --type suppressor --service svc_00 --mesh mesh/
storm deploy --type levee --service svc_01 --limit 512mb --mesh mesh/
storm deploy --type rod --service svc_02 --mesh mesh/
```

### Final verdict

```bash
storm verdict --mesh mesh/
```

All commands support `--json` for machine-readable output.

## Architecture

```
storm/
├── cli.py          # argparse CLI with all subcommands
├── mesh.py         # mesh spawn, load, save, and action logging
├── doppler.py      # velocity couplets and vorticity computation
├── track.py        # tornado track and EF rating
├── hail.py         # hail core monitor with size thresholds
├── lightning.py    # lightning strike and thunder propagation
├── surge.py        # shallow-water surge simulation
└── score.py        # final score and verdict computation
```

The CLI is built with `argparse` and requires zero external dependencies. All simulation algorithms run in pure Python using the standard library (`math`, `random`, `json`, `collections`, `heapq`).

## Running Tests

```bash
pytest tests/ -v
```

The test suite covers velocity couplet invariants, tornado track accuracy, hail growth thresholds, lightning thunder radius, surge hydrodynamics, CLI integration, and performance baselines.
