from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_operational_replay_generates_outputs():
    result = subprocess.run(
        [sys.executable, "scripts/run_operational_replay.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert (ROOT / "outputs" / "operational_replay_log.csv").exists()
    assert (ROOT / "outputs" / "recalibration_summary.csv").exists()
    assert (ROOT / "reports" / "operational_replay_report.md").exists()
    assert (ROOT / "reports" / "model_operations_runbook.md").exists()


def test_replay_measures_only_successful_current_outputs(tmp_path, monkeypatch):
    import importlib.util
    import json

    import pandas as pd

    spec = importlib.util.spec_from_file_location("operational_replay", ROOT / "scripts/run_operational_replay.py")
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    outcomes = iter(("pass", "empty_failure", "partial_failure", "invalid"))
    used_paths = set()

    def fake_run(args, **kwargs):
        attempt = next(outcomes)
        output = Path(args[-1]) / "outputs"
        assert args[-2] == "--run-root" and output not in used_paths
        used_paths.add(output)
        output.mkdir()
        if attempt != "empty_failure":
            (output / "release_decision.json").write_text(json.dumps({"release_decision": "PASS", "false_pass_rate": 0.0}))
        if attempt in ("invalid", "pass"):
            (output / "validation_health_scores.csv").write_text("validation_health_score\n92\n")
            (output / "model_risk_findings.csv").write_text("severity\n")
            (output / "backtesting_summary.csv").write_text(
                "recent_250_exceptions,traffic_light_zone\n1,GREEN\n" if attempt == "pass" else "wrong\n1\n"
            )
        return subprocess.CompletedProcess(args, int(attempt.endswith("failure")), "", "")

    monkeypatch.setattr(replay.subprocess, "run", fake_run)
    rows = pd.DataFrame([replay.run_pipeline_once(i, str(i), tmp_path) for i in range(4)])
    assert rows["run_status"].tolist() == ["SUCCEEDED", "FAILED", "FAILED", "FAILED"]
    assert rows.loc[1:, ["release_decision", "validation_health_score", "recalibration_trigger"]].isna().all().all()
    summary = replay.build_recalibration_summary(rows).iloc[0]
    assert (summary["num_decided_runs"], summary["num_failed_runs"]) == (1, 3)
    assert (summary["pass_rate"], summary["decided_pass_rate"]) == (0.25, 1.0)
    assert pd.isna(replay.build_recalibration_summary(rows.iloc[1:]).iloc[0]["decided_pass_rate"])
