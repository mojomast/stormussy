"""Score & verdict computation."""

from pathlib import Path

from storm.mesh import load_actions, load_meta


def compute_score(mesh_path: Path, actions_log: list[dict] | None = None) -> dict[str, object]:
    """Compute final score from actions log.

    actions_log: list of dicts with keys: action, target, time, success
    Scoring: detection latency, track accuracy, mitigation
    """
    meta = load_meta(mesh_path)
    if actions_log is None:
        actions_log = load_actions(mesh_path)

    detection_bonus = sum(
        1000 - a["time"] * 10 for a in actions_log if a["action"] == "warn"
    )
    mitigation_bonus = sum(
        500 for a in actions_log if a["action"] == "deploy" and a.get("success", False)
    )
    false_alarm_penalty = sum(
        200 for a in actions_log if a["action"] == "warn" and not a.get("success", False)
    )
    raw_score = max(0, detection_bonus + mitigation_bonus - false_alarm_penalty)

    # Compute detailed stats
    systems = meta.get("systems", [])
    warnings = [a for a in actions_log if a["action"] == "warn"]
    deploys = [a for a in actions_log if a["action"] == "deploy" and a.get("success", False)]

    detection_latency = 0.0
    if warnings:
        detection_latency = sum(a["time"] for a in warnings) / len(warnings)

    track_accuracy = 0.0
    if warnings:
        track_accuracy = sum(1.0 for a in warnings if a.get("success", False)) / len(warnings) * 100

    requests_saved = len(deploys) * 500 + len(warnings) * 200
    caches_preserved = sum(1 for a in deploys if "suppressor" in str(a.get("target", "")))
    ooms_prevented = sum(1 for a in deploys if "levee" in str(a.get("target", "")))

    return {
        "detection_latency": round(detection_latency, 1),
        "track_accuracy": round(track_accuracy, 1),
        "requests_saved": requests_saved,
        "caches_preserved": caches_preserved,
        "ooms_prevented": ooms_prevented,
        "final_score": raw_score,
    }
