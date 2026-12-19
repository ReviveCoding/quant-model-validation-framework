# Pricing Gate Metrics

Generated: 2026-12-13

## Baseline vs final validation summary

| metric                        | value                | interpretation                                                              |
|:------------------------------|:---------------------|:----------------------------------------------------------------------------|
| evaluation_cases              | 24                   | Options excluded from ridge fitting. Denominator for both false-pass rates. |
| baseline_risky_cases          | 3                    | Uncorrected MC price below Black-Scholes by more than 3.2% of max(\|BS\|, 1). |
| baseline_false_pass_cases     | 3                    | Reference risks passed by the raw tolerance gate.                           |
| final_false_pass_cases        | 1                    | Same reference risks passed by the corrected asymmetric gate.               |
| baseline_false_pass_rate      | 0.125                | Baseline false passes per evaluation option.                                |
| final_false_pass_rate         | 0.041666666666666664 | Final false passes per evaluation option, used for release.                 |
| relative_false_pass_reduction | 0.6666666666666667   | Relative change against baseline. Undefined for a zero baseline.            |
| final_block_cases             | 0                    | Corrected asymmetric gate BLOCK cases.                                      |
| high_or_critical_findings     | 0                    | Findings requiring review or blocking release.                              |
| final_release_decision        | PASS                 | Global decision using health, findings and measured final rate.             |

## Interpretation

This small synthetic comparison measures missed original underpricing. The reference and asymmetric rule share a threshold. Report counts alongside rates and check the separate MAE result.

## Residual error correction on the same options

|   train_cases |   evaluation_cases |   baseline_mae |   corrected_mae |   relative_mae_reduction | residual_model          |
|--------------:|-------------------:|---------------:|----------------:|-------------------------:|:------------------------|
|            56 |                 24 |       0.293582 |        0.297351 |               -0.0128372 | closed_form_numpy_ridge |
