from __future__ import annotations

import json
import subprocess
import sys
import time
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
REPORTS = ROOT / "reports"


def read_run_metrics(output: Path) -> dict:
    release = json.loads((output / "release_decision.json").read_text(encoding="utf-8"))
    status = release.get("release_decision", release.get("decision"))
    if status not in {"PASS", "REVIEW", "BLOCK"}:
        raise ValueError("Missing or invalid release decision")
    health = pd.read_csv(output / "validation_health_scores.csv")
    findings = pd.read_csv(output / "model_risk_findings.csv")
    backtest = pd.read_csv(output / "backtesting_summary.csv")
    health_score = float(health["validation_health_score"].iloc[0])
    # The release gate records the actual false-pass rate used in the decision.
    false_pass = float(release["false_pass_rate"])
    recent_exceptions = float(backtest["recent_250_exceptions"].iloc[0])
    traffic_light_zone = backtest["traffic_light_zone"].iloc[0]
    if not np.isfinite([health_score, false_pass, recent_exceptions]).all():
        raise ValueError("Non-finite replay metrics")
    if traffic_light_zone not in {"GREEN", "YELLOW", "RED"}:
        raise ValueError("Missing or invalid backtest zone")
    severities = findings["severity"]
    if not severities.isin(["LOW", "MEDIUM", "HIGH", "CRITICAL"]).all():
        raise ValueError("Missing or invalid finding severity")
    high_or_critical = int(severities.isin(["HIGH", "CRITICAL"]).sum())
    return {
        "release_decision": status,
        "validation_health_score": health_score,
        "false_pass_rate": false_pass,
        "high_or_critical_findings": high_or_critical,
        "recent_250_exceptions": recent_exceptions,
        "traffic_light_zone": traffic_light_zone,
        "recalibration_trigger": bool(status in {"REVIEW", "BLOCK"} or high_or_critical
                                      or health_score < 85 or false_pass > 0
                                      or traffic_light_zone in {"YELLOW", "RED"}),
    }


def run_pipeline_once(run_id: int, operating_day: str, session: Path | None = None) -> dict:
    start = time.perf_counter()
    row = dict.fromkeys(("run_id", "operating_day", "return_code", "runtime_seconds", "release_decision", "validation_health_score", "false_pass_rate",
                         "high_or_critical_findings", "recent_250_exceptions",
                         "traffic_light_zone", "recalibration_trigger"))
    row.update(run_id=run_id, operating_day=operating_day, run_status="FAILED",
               return_code=None, stdout_tail="", stderr_tail="", error=None)
    with tempfile.TemporaryDirectory(prefix=f"run-{run_id}-", dir=session) as temp:
        try:
            process = subprocess.run(
                [sys.executable, str(ROOT / "scripts/run_pipeline.py"), "--run-root", temp],
                cwd=ROOT, capture_output=True, text=True,
            )
            row.update(return_code=process.returncode, stdout_tail=process.stdout[-300:],
                       stderr_tail=process.stderr[-300:])
            if process.returncode == 0:
                row.update(read_run_metrics(Path(temp) / "outputs"))
                row["run_status"] = "SUCCEEDED"
            else:
                row["error"] = f"Pipeline exited with status {process.returncode}"
        except (OSError, ValueError, TypeError, AttributeError, KeyError, IndexError) as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"
    row["runtime_seconds"] = round(time.perf_counter() - start, 4)
    return row


def build_recalibration_summary(log: pd.DataFrame) -> pd.DataFrame:
    valid = log["run_status"].eq("SUCCEEDED")
    passed = valid & log["release_decision"].eq("PASS")
    return pd.DataFrame(
        [
            {
                "num_operating_runs": len(log),
                "num_decided_runs": int(valid.sum()),
                "num_failed_runs": int((~valid).sum()),
                "pass_rate": round(passed.mean(), 4),
                "decided_pass_rate": round(passed[valid].mean(), 4),
                "review_or_block_rate": round(log["release_decision"].isin(["REVIEW", "BLOCK"]).mean(), 4),
                "recalibration_trigger_rate": round(log["recalibration_trigger"].mean(), 4),
                "avg_runtime_seconds": round(log["runtime_seconds"].mean(), 4),
                "max_runtime_seconds": round(log["runtime_seconds"].max(), 4),
                "avg_validation_health_score": round(log["validation_health_score"].mean(), 4),
                "min_validation_health_score": round(log["validation_health_score"].min(), 4),
                "max_recent_250_exceptions": round(log["recent_250_exceptions"].max(), 4),
            }
        ]
    )


def write_reports(log: pd.DataFrame, summary: pd.DataFrame) -> None:
    REPORTS.mkdir(exist_ok=True, parents=True)

    report = [
        "# Operational Replay & Recalibration Experiment",
        "",
        "This experiment simulates repeated local operating-day validation runs for the quant model validation framework.",
        "It is a non-production, synthetic/public-sample operational replay designed to test run repeatability, release-gate stability, monitoring behavior, and recalibration triggers.",
        "",
        "## Summary",
        "",
        summary.to_markdown(index=False),
        "",
        "## Operating Run Log",
        "",
        log[
            [
                "run_id",
                "operating_day",
                "run_status",
                "error",
                "runtime_seconds",
                "release_decision",
                "validation_health_score",
                "false_pass_rate",
                "recent_250_exceptions",
                "traffic_light_zone",
                "recalibration_trigger",
            ]
        ].to_markdown(index=False),
        "",
        "## Interpretation",
        "",
        "- PASS across repeated runs indicates stable local/GitHub runnable behavior.",
        "- A recalibration trigger does not imply production model failure; it flags conditions that would require review in a model-risk workflow.",
        "- This is not a regulatory capital engine and should be described as a synthetic/public-sample operational replay.",
    ]

    (REPORTS / "operational_replay_report.md").write_text("\n".join(report), encoding="utf-8")

    runbook = [
        "# Model Operations Runbook",
        "",
        "## Purpose",
        "Provide a lightweight operating procedure for running the non-production quant model validation framework.",
        "",
        "## Standard Run",
        "```bash",
        "python scripts/run_pipeline.py",
        "python -m pytest -q",
        "python scripts/evaluate_performance.py",
        "python scripts/run_operational_replay.py",
        "```",
        "",
        "## Review Triggers",
        "- Release decision is REVIEW or BLOCK.",
        "- Validation health score drops below 85.",
        "- False-pass rate is above 0.",
        "- High or critical model-risk findings appear.",
        "- Recent 250-day traffic-light zone is YELLOW or RED.",
        "",
        "## Escalation",
        "Document the breach, inspect model-risk findings, compare champion/challenger outputs, rerun assumption sensitivity, and record compensating controls.",
        "",
        "## Claim Boundary",
        "This runbook supports a local, synthetic/public-sample, non-production validation project. It does not claim production trading, official regulatory capital, or bank-approved model use.",
    ]

    (REPORTS / "model_operations_runbook.md").write_text("\n".join(runbook), encoding="utf-8")


def main() -> None:
    OUTPUTS.mkdir(exist_ok=True, parents=True)
    REPORTS.mkdir(exist_ok=True, parents=True)

    operating_days = pd.date_range("2026-06-01", periods=5, freq="B")
    rows = []

    with tempfile.TemporaryDirectory(prefix="quant-replay-") as session:
        for i, day in enumerate(operating_days, start=1):
            rows.append(run_pipeline_once(i, str(day.date()), Path(session)))

    log = pd.DataFrame(rows)
    summary = build_recalibration_summary(log)

    log.to_csv(OUTPUTS / "operational_replay_log.csv", index=False)
    summary.to_csv(OUTPUTS / "recalibration_summary.csv", index=False)
    write_reports(log, summary)

    status = "PASS" if (log["run_status"].eq("SUCCEEDED").all() and summary["pass_rate"].iloc[0] >= 0.8) else "REVIEW"

    print("Operational replay completed.")
    print(f"Status: {status}")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
