# Operational Replay & Recalibration Experiment

This experiment simulates repeated local operating-day validation runs for the quant model validation framework.
It is a non-production, synthetic/public-sample operational replay designed to test run repeatability, release-gate stability, monitoring behavior, and recalibration triggers.

## Summary

|   num_operating_runs |   num_decided_runs |   num_failed_runs |   pass_rate |   decided_pass_rate |   review_or_block_rate |   recalibration_trigger_rate |   avg_runtime_seconds |   max_runtime_seconds |   avg_validation_health_score |   min_validation_health_score |   max_recent_250_exceptions |
|---------------------:|-------------------:|------------------:|------------:|--------------------:|-----------------------:|-----------------------------:|----------------------:|----------------------:|------------------------------:|------------------------------:|----------------------------:|
|                    5 |                  5 |                 0 |           1 |                   1 |                      0 |                            1 |                1.7761 |                1.8141 |                            92 |                            92 |                           3 |

## Operating Run Log

|   run_id | operating_day   | run_status   | error   |   runtime_seconds | release_decision   |   validation_health_score |   false_pass_rate |   recent_250_exceptions | traffic_light_zone   | recalibration_trigger   |
|---------:|:----------------|:-------------|:--------|------------------:|:-------------------|--------------------------:|------------------:|------------------------:|:---------------------|:------------------------|
|        1 | 2026-06-01      | SUCCEEDED    |         |            1.7539 | PASS               |                        92 |         0.0416667 |                       3 | GREEN                | True                    |
|        2 | 2026-06-02      | SUCCEEDED    |         |            1.8141 | PASS               |                        92 |         0.0416667 |                       3 | GREEN                | True                    |
|        3 | 2026-06-03      | SUCCEEDED    |         |            1.7943 | PASS               |                        92 |         0.0416667 |                       3 | GREEN                | True                    |
|        4 | 2026-06-04      | SUCCEEDED    |         |            1.8061 | PASS               |                        92 |         0.0416667 |                       3 | GREEN                | True                    |
|        5 | 2026-06-05      | SUCCEEDED    |         |            1.7121 | PASS               |                        92 |         0.0416667 |                       3 | GREEN                | True                    |

## Interpretation

- PASS across repeated runs indicates stable local/GitHub runnable behavior.
- A recalibration trigger does not imply production model failure; it flags conditions that would require review in a model-risk workflow.
- This is not a regulatory capital engine and should be described as a synthetic/public-sample operational replay.