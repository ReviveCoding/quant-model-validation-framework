# False passes in a Monte Carlo pricing check

Technical report · quant-model-validation-framework

A pricing correction can reduce the number of materially underpriced options that pass validation even if mean absolute error increases. The experiment uses the same 24 evaluation contracts for both quantities and freezes the reference risk label before applying either decision rule.

## Construction

The pipeline fits a ridge residual correction on 56 synthetic options. On the remaining 24, let $B$ denote the Black-Scholes reference and $M$ the original Monte Carlo estimate. A reference risk occurs when $B-M>0.032\max(|B|,1)$. Keeping the label tied to the original estimate prevents the challenger from changing which cases count as risky.

For each gate, count risky cases receiving a pass and divide by all 24 evaluation options. This answers how often the entire evaluation flow lets a risk through. Conditioning instead on the three risky options answers how frequently the gate misses a known risk.

## Paired diagnostic

| Quantity | Raw tolerance | Corrected asymmetric gate |
| --- | ---: | ---: |
| False passes | 3 | 1 |
| Per evaluation case | 12.50% | 4.17% |
| Conditional on reference risk | 100% | 33.33% |
| Pricing MAE | 0.2936 | 0.2974 |

Two fewer false passes produce a 66.7% relative reduction, while mean error rises by 0.0038. With only three risky cases, changing one disposition moves the conditional miss rate by 33.33 percentage points. The result is sensitive to both the sample and the threshold.

## Independent checks

Run `python scripts/run_ablation_study.py` to reconcile case-level decisions with the summary. Keep market-risk backtesting separate. Its eight exceptions over 550 observations and three in the most recent 250 use dates as observations. Those counts cannot enlarge the option validation sample or establish that the correction generalizes to a live portfolio.

## Source record

- [Project documentation at 7a5ac0c29](https://github.com/ReviveCoding/quant-model-validation-framework/blob/7a5ac0c29ade1169440860a631eb835ea2237109/README.md)
- [outputs/baseline_vs_final_validation_summary.csv](https://github.com/ReviveCoding/quant-model-validation-framework/blob/7a5ac0c29ade1169440860a631eb835ea2237109/outputs/baseline_vs_final_validation_summary.csv)
- [reports/pricing_validation_report.md](https://github.com/ReviveCoding/quant-model-validation-framework/blob/7a5ac0c29ade1169440860a631eb835ea2237109/reports/pricing_validation_report.md)
- [outputs/backtesting_summary.csv](https://github.com/ReviveCoding/quant-model-validation-framework/blob/7a5ac0c29ade1169440860a631eb835ea2237109/outputs/backtesting_summary.csv)
- [scripts/run_ablation_study.py](https://github.com/ReviveCoding/quant-model-validation-framework/blob/7a5ac0c29ade1169440860a631eb835ea2237109/scripts/run_ablation_study.py)
