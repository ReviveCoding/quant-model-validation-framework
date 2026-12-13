from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from governance.baseline_final_summary import measure_pricing_gates, write_ablation


def read_scores(output: Path) -> pd.DataFrame:
    """Reconstruct measured variants and reject stale or inconsistent pipeline outputs."""
    raw = pd.read_csv(output / "benchmark_comparison.csv", float_precision="round_trip")
    corrected = pd.read_csv(output / "asymmetric_validation_envelope.csv", float_precision="round_trip")
    if "split" not in raw or not raw["split"].eq("train").any():
        raise ValueError("Missing training/evaluation split. Rerun the pipeline.")
    scores = measure_pricing_gates(raw, corrected)
    summary = pd.read_csv(output / "baseline_vs_final_validation_summary.csv").set_index(
        "metric", verify_integrity=True
    )["value"]
    for variant in ("baseline", "final"):
        for metric in ("false_pass_rate", "false_pass_cases"):
            if not math.isclose(float(summary[f"{variant}_{metric}"]), scores.loc[variant, metric]):
                raise ValueError(f"Inconsistent {variant} {metric}. Rerun the pipeline.")
    decision = json.loads((output / "release_decision.json").read_text(encoding="utf-8"))
    if not math.isclose(decision["false_pass_rate"], scores.loc["final", "false_pass_rate"]):
        raise ValueError("Release rate disagrees with the measured final rate")
    return scores


def main() -> None:
    scores = read_scores(ROOT / "outputs")
    write_ablation(scores, ROOT)
    print(scores.to_string())


if __name__ == "__main__":
    main()
