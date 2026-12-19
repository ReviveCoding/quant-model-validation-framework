# Validation Health Report

Generated: 2026-12-13

## Health score

|   validation_health_score |   finding_penalty | health_decision   |
|--------------------------:|------------------:|:------------------|
|                        92 |                 8 | PASS              |

## False-pass rate

0.041666666666666664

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

## ES tail diagnostics

| method                |   alpha |   var_99 |   es_99 |   es_var_ratio |   tail_observations |   exceedance_rate |   realized_tail_mean_loss |   es_minus_realized_tail_mean | status   | claim_boundary                                                               |
|:----------------------|--------:|---------:|--------:|---------------:|--------------------:|------------------:|--------------------------:|------------------------------:|:---------|:-----------------------------------------------------------------------------|
| historical            |    0.99 |  24056.4 | 28054.3 |        1.16619 |                   8 |           0.01    |                   28054.3 |                         0     | PASS     | ES tail diagnostic for model validation; not a formal regulatory ES backtest |
| normal_monte_carlo    |    0.99 |  25093.1 | 29001   |        1.15574 |                   7 |           0.00875 |                   28502.3 |                       498.725 | PASS     | ES tail diagnostic for model validation; not a formal regulatory ES backtest |
| student_t_monte_carlo |    0.99 |  28237.3 | 39991   |        1.41625 |                   3 |           0.00375 |                   31076.3 |                      8914.68  | PASS     | ES tail diagnostic for model validation; not a formal regulatory ES backtest |

## APL/HPL proxy comparison

|   apl_recent_250_exceptions |   hpl_recent_250_exceptions |   apl_hpl_exception_gap |   apl_hpl_correlation |   residual_std_share | status   | claim_boundary                                                            |
|----------------------------:|----------------------------:|------------------------:|----------------------:|---------------------:|:---------|:--------------------------------------------------------------------------|
|                           3 |                           4 |                       1 |               0.92933 |             0.369745 | PASS     | APL/HPL backtesting proxy only; not an official FRTB P&L attribution test |

## Asymmetric envelope status counts

| asymmetric_status   |   count |
|:--------------------|--------:|
| PASS                |      20 |
| REVIEW              |       4 |
