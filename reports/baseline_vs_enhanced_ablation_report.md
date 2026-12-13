# Pricing gate ablation

All three gates score the same options excluded from ridge fitting.
Baseline applies the symmetric tolerance to the raw error. Corrected tolerance applies it to the ridge residual.
The final gate applies the asymmetric penalty using the sign of the residual.

A false pass is a PASS on an original MC price more than 3.2% of max(|BS|, 1) below Black-Scholes.
Rates divide by all evaluation options. Relative reduction is undefined when baseline has zero false passes.

| framework_version   |   evaluation_cases |   risky_cases |   pass_cases |   review_cases |   block_cases |   false_pass_cases |   false_pass_rate |   false_pass_reduction_vs_baseline_pct |
|:--------------------|-------------------:|--------------:|-------------:|---------------:|--------------:|-------------------:|------------------:|---------------------------------------:|
| baseline            |                 24 |             3 |           23 |              1 |             0 |                  3 |         0.125     |                                 0      |
| corrected_tolerance |                 24 |             3 |           23 |              1 |             0 |                  3 |         0.125     |                                 0      |
| final               |                 24 |             3 |           20 |              4 |             0 |                  1 |         0.0416667 |                                66.6667 |

This synthetic comparison measures how often each gate overlooks original underpricing.
The risk definition and the asymmetric rule share a threshold. The comparison cannot establish an independent risk reduction.
Portfolio-level diagnostics and the release decision do not assign per-option decisions.