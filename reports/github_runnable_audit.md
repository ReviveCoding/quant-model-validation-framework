# Local and GitHub Runnable Audit

Generated: 2026-12-13

## Required structure

| item                     | exists   | type   |
|:-------------------------|:---------|:-------|
| README.md                | True     | file   |
| PROJECT_CARD.md          | True     | file   |
| Makefile                 | True     | file   |
| pyproject.toml           | True     | file   |
| requirements.txt         | True     | file   |
| .gitignore               | True     | file   |
| Dockerfile               | True     | file   |
| .dockerignore            | True     | file   |
| .github/workflows/ci.yml | True     | file   |
| scripts/run_pipeline.py  | True     | file   |
| tests                    | True     | dir    |
| src                      | True     | dir    |
| configs                  | True     | dir    |
| outputs                  | True     | dir    |
| reports                  | True     | dir    |

## Non-GitHub artifacts detected

None detected.

## Artifact manifest sample

| artifact                                   |   size_bytes | sha256_12    |
|:-------------------------------------------|-------------:|:-------------|
| README.md                                  |         5843 | bb289c6a39ad |
| PROJECT_CARD.md                            |         3308 | f54b750fd387 |
| Makefile                                   |          544 | 9aea53b0963c |
| pyproject.toml                             |          272 | 72a0ebedfc7e |
| requirements.txt                           |           95 | d83db53bcfd5 |
| Dockerfile                                 |          335 | 933fbe21fb17 |
| .dockerignore                              |          105 | cfa93e19df4d |
| .gitignore                                 |           66 | 6cacbe87ff9e |
| configs/backtesting_config.yaml            |           58 | 8baec97a908e |
| configs/model_inventory.yaml               |         1416 | 312d84d78b51 |
| configs/monte_carlo_config.yaml            |          120 | 1199a1278c11 |
| configs/numerical_tolerance.yaml           |          185 | a9b71a49a5e7 |
| configs/pricing_config.yaml                |          229 | d61babe565cc |
| configs/release_gates.yaml                 |          200 | 3040ef6687e2 |
| configs/stress_config.yaml                 |          439 | bbdad6dfcbe6 |
| configs/validation_thresholds.yaml         |          298 | 59090f03a323 |
| src/__init__.py                            |            0 | e3b0c44298fc |
| src/benchmarks/__init__.py                 |            0 | e3b0c44298fc |
| src/benchmarks/finite_difference_checks.py |          374 | a5f963501acb |
| src/dashboard/__init__.py                  |            0 | e3b0c44298fc |

## Local run commands

`python scripts/run_pipeline.py`, `pytest -q`, `make run`, `make test`.

## CI recommendation

GitHub Actions workflow included under `.github/workflows/ci.yml`; outputs/reports can be regenerated locally.
