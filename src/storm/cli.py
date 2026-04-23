"""CLI interface using argparse."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from storm.doppler import doppler_sweep
from storm.hail import hail_monitor
from storm.lightning import lightning_map
from storm.mesh import append_action, load_actions, load_meta, save_actions, spawn_mesh
from storm.score import compute_score
from storm.surge import storm_surge
from storm.track import track_service


def _create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="storm",
        description="Storm — Severe Weather Meteorology for Distributed Systems Failure Simulation",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # spawn
    spawn_parser = subparsers.add_parser("spawn", help="Generate a service mesh with weather systems")
    spawn_parser.add_argument("--services", type=int, default=12)
    spawn_parser.add_argument("--systems", type=int, default=3)
    spawn_parser.add_argument("--seed", type=int, default=None)
    spawn_parser.add_argument("--output", type=Path, default=Path("mesh"))
    spawn_parser.add_argument("--json", action="store_true", default=False)

    # doppler
    doppler_parser = subparsers.add_parser("doppler", help="Doppler radar sweep")
    doppler_parser.add_argument("--sweep", action="store_true", default=False)
    doppler_parser.add_argument("--mesh", type=Path, required=True)
    doppler_parser.add_argument("--render", default="text")
    doppler_parser.add_argument("--json", action="store_true", default=False)

    # scan
    scan_parser = subparsers.add_parser("scan", help="Detailed scan of a failure mode")
    scan_parser.add_argument("--mode", choices=["mesocyclone"], required=True)
    scan_parser.add_argument("--service", required=True)
    scan_parser.add_argument("--threshold", type=float, default=1.5)
    scan_parser.add_argument("--mesh", type=Path, required=True)
    scan_parser.add_argument("--json", action="store_true", default=False)

    # track
    track_parser = subparsers.add_parser("track", help="Tornado track tracing")
    track_parser.add_argument("--service", required=True)
    track_parser.add_argument("--lookahead", type=int, default=5)
    track_parser.add_argument("--mesh", type=Path, required=True)
    track_parser.add_argument("--json", action="store_true", default=False)

    # warn
    warn_parser = subparsers.add_parser("warn", help="Issue warning and arm mitigations")
    warn_parser.add_argument("--services", required=True)
    warn_parser.add_argument("--type", choices=["tornado", "surge", "hail"], required=True)
    warn_parser.add_argument("--mesh", type=Path, required=True)
    warn_parser.add_argument("--json", action="store_true", default=False)

    # hail
    hail_parser = subparsers.add_parser("hail", help="Hail monitor")
    hail_parser.add_argument("--cache", required=True)
    hail_parser.add_argument("--live", action="store_true", default=False)
    hail_parser.add_argument("--mesh", type=Path, required=True)
    hail_parser.add_argument("--json", action="store_true", default=False)

    # lightning
    lightning_parser = subparsers.add_parser("lightning", help="Lightning map")
    lightning_parser.add_argument("--grid", action="store_true", default=False)
    lightning_parser.add_argument("--mesh", type=Path, required=True)
    lightning_parser.add_argument("--threshold", type=float, default=200.0)
    lightning_parser.add_argument("--json", action="store_true", default=False)

    # surge
    surge_parser = subparsers.add_parser("surge", help="Storm surge simulation")
    surge_parser.add_argument("--origin", required=True)
    surge_parser.add_argument("--duration", type=int, default=120)
    surge_parser.add_argument("--render", default="ascii")
    surge_parser.add_argument("--mesh", type=Path, required=True)
    surge_parser.add_argument("--json", action="store_true", default=False)

    # deploy
    deploy_parser = subparsers.add_parser("deploy", help="Deploy sensor or mitigation")
    deploy_parser.add_argument("--type", choices=["probe", "suppressor", "levee", "rod"], required=True)
    deploy_parser.add_argument("--service", required=True)
    deploy_parser.add_argument("--limit", default=None)
    deploy_parser.add_argument("--mesh", type=Path, required=True)
    deploy_parser.add_argument("--json", action="store_true", default=False)

    # verdict
    verdict_parser = subparsers.add_parser("verdict", help="Reveal genesis map and final score")
    verdict_parser.add_argument("--mesh", type=Path, required=True)
    verdict_parser.add_argument("--json", action="store_true", default=False)

    return parser


def cmd_spawn(args: argparse.Namespace) -> int:
    meta = spawn_mesh(
        output=args.output,
        n_services=args.services,
        n_systems=args.systems,
        seed=args.seed,
    )
    if getattr(args, "json", False):
        print(json.dumps({
            "output": str(args.output),
            "services": len(meta["services"]),
            "systems": len(meta["systems"]),
            "grid": f"{int(len(meta['services'])**0.5)}x{int(len(meta['services'])**0.5)}",
        }))
    else:
        side = int(len(meta["services"]) ** 0.5)
        print(f"Mesh spawned: {args.output}")
        print(f"Services: {len(meta['services'])}")
        print(f"Active systems: {len(meta['systems'])} (genesis map hidden until game end)")
        print(f"Grid: {side}x{side}")
    return 0


def cmd_doppler(args: argparse.Namespace) -> int:
    velocities, vorticity = doppler_sweep(args.mesh)
    services = sorted(velocities.keys())
    if getattr(args, "json", False):
        data = [
            {
                "service": s,
                "inbound": velocities[s][0],
                "outbound": velocities[s][1],
                "vorticity": vorticity[s],
                "verdict": "MESOCYCLONE" if vorticity[s] > 1.5 else ("rotating" if vorticity[s] > 0.5 else "calm"),
            }
            for s in services
        ]
        print(json.dumps(data))
    else:
        print(f"{'Service':<16} {'Inbound':>8} {'Outbound':>8} {'Vorticity':>10} {'Verdict':<12}")
        print("-" * 60)
        for s in services:
            v = vorticity[s]
            verdict = "MESOCYCLONE" if v > 1.5 else ("rotating" if v > 0.5 else "calm")
            print(f"{s:<16} {velocities[s][0]:>8.0f} {velocities[s][1]:>8.1f} {v:>10.2f} {verdict:<12}")
    return 0


def cmd_scan(args: argparse.Namespace) -> int:
    velocities, vorticity = doppler_sweep(args.mesh)
    service = args.service
    threshold = args.threshold
    v = vorticity.get(service, 0.0)

    # Compute depth by checking vorticity across tiers
    meta = load_meta(args.mesh)
    depth = 0
    if v > threshold:
        depth = 3

    prob = min(100, max(0, int((v / threshold) * 50)))
    if getattr(args, "json", False):
        print(json.dumps({
            "service": service,
            "shear": round(v, 2),
            "depth": depth,
            "tornado_probability": prob,
            "suggested_action": "deploy probe + issue warning" if v > threshold else "monitor",
        }))
    else:
        print(f"{service}: rotational shear = {v:.2f}, depth = {depth} tiers")
        print(f"Tornado probability: {prob} %")
        if v > threshold:
            print("Suggested action: deploy probe + issue warning")
        else:
            print("Suggested action: monitor")
    return 0


def cmd_track(args: argparse.Namespace) -> int:
    results = track_service(args.mesh, args.service, args.lookahead)
    if getattr(args, "json", False):
        data = [
            {
                "hop": r[0],
                "service": r[1],
                "funnel_width": r[2],
                "ef_rating": r[3],
                "eta": r[4],
            }
            for r in results
        ]
        print(json.dumps(data))
    else:
        print(f"{'Hop':>3} {'Service':<16} {'Funnel width':>12} {'EF rating':>10} {'ETA':>6}")
        print("-" * 55)
        for hop, svc, width, ef, eta in results:
            print(f"{hop:>3} {svc:<16} {width:>12} {ef:>10} {eta:>6}")
    return 0


def cmd_warn(args: argparse.Namespace) -> int:
    services = [s.strip() for s in args.services.split(",")]
    warn_type = args.type
    meta = load_meta(args.mesh)
    valid_services = set(meta["services"])
    success = all(s in valid_services for s in services)

    now = datetime.now(timezone.utc).timestamp()
    for s in services:
        append_action(args.mesh, {
            "action": "warn",
            "target": s,
            "time": int(now) % 1000,  # synthetic time within game
            "success": success and s in valid_services,
            "type": warn_type,
        })

    if getattr(args, "json", False):
        print(json.dumps({
            "services": services,
            "type": warn_type,
            "armed": success,
        }))
    else:
        print("Warning polygon active. Circuit breakers armed.")
        print("If cascade crosses boundary, auto-break triggers in 200 ms.")
    return 0


def cmd_hail(args: argparse.Namespace) -> int:
    result = hail_monitor(args.mesh, args.cache)
    if getattr(args, "json", False):
        print(json.dumps(result))
    else:
        print(f"Hail size: {result['size']}")
        print(f"Duplication factor: {result['factor']}")
        print(f"Damage: {result['damage']:.1f} % evictions")
        if result["factor"] > 0:
            print("Suggested action: suppressor deploy")
    return 0


def cmd_lightning(args: argparse.Namespace) -> int:
    strikes = lightning_map(args.mesh, args.threshold)
    if getattr(args, "json", False):
        print(json.dumps(strikes))
    else:
        for strike in strikes:
            print(
                f"Strike at {datetime.now(timezone.utc).strftime('%H:%M:%S.%f')[:-3]} "
                f"{strike['service']} latency={strike['latency_ms']} ms"
            )
            print(f"  Thunder radius: {strike['thunder_radius']} services")
            print(f"  Rod installed at {strike['service']}. Grounded.")
    return 0


def cmd_surge(args: argparse.Namespace) -> int:
    water, inundation = storm_surge(args.mesh, args.origin, args.duration)
    if getattr(args, "json", False):
        print(json.dumps({
            "origin": args.origin,
            "final_water": {k: round(v, 3) for k, v in water.items()},
            "inundation": [
                {"time": t, "flooded": flooded} for t, flooded in inundation
            ],
        }))
    else:
        print(f"Surge height at {args.origin}: {water[args.origin]:.1f} GB/s")
        print("Inundation map (services at risk of OOM):")
        seen = set()
        for t, flooded in inundation[:10]:
            for s in flooded:
                if s not in seen:
                    seen.add(s)
                    print(f"  {s:<16} in {t} s")
    return 0


def cmd_deploy(args: argparse.Namespace) -> int:
    deploy_type = args.type
    service = args.service
    meta = load_meta(args.mesh)
    success = service in meta["services"]

    now = datetime.now(timezone.utc).timestamp()
    append_action(args.mesh, {
        "action": "deploy",
        "target": f"{deploy_type}:{service}",
        "time": int(now) % 1000,
        "success": success,
        "limit": args.limit,
    })

    if getattr(args, "json", False):
        print(json.dumps({
            "type": deploy_type,
            "service": service,
            "success": success,
        }))
    else:
        if deploy_type == "suppressor":
            print("Suppressor active. Retry deduplication enabled.")
            print("Hail growth halted at marble size.")
        elif deploy_type == "levee":
            limit = args.limit or "512mb"
            print(f"Levee active. {service} memory capped at {limit}.")
            print("Surge redirected to downstream services.")
        elif deploy_type == "rod":
            print(f"Rod installed at {service}. Grounded.")
        else:
            print(f"Probe deployed to {service}.")
    return 0


def cmd_verdict(args: argparse.Namespace) -> int:
    score = compute_score(args.mesh)
    meta = load_meta(args.mesh)
    if getattr(args, "json", False):
        out = {
            "score": score,
            "systems": meta["systems"],
        }
        print(json.dumps(out))
    else:
        print(f"Detection latency: {score['detection_latency']} s average")
        print(f"Track accuracy: {score['track_accuracy']} %")
        print(
            f"Damage mitigated: {score['requests_saved']} requests saved, "
            f"{score['caches_preserved']} cache preserved, "
            f"{score['ooms_prevented']} OOMs"
        )
        print(f"Final score: {score['final_score']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _create_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    commands = {
        "spawn": cmd_spawn,
        "doppler": cmd_doppler,
        "scan": cmd_scan,
        "track": cmd_track,
        "warn": cmd_warn,
        "hail": cmd_hail,
        "lightning": cmd_lightning,
        "surge": cmd_surge,
        "deploy": cmd_deploy,
        "verdict": cmd_verdict,
    }

    handler = commands.get(args.command)
    if handler is None:
        parser.print_help()
        return 1

    return handler(args)


if __name__ == "__main__":
    sys.exit(main())
