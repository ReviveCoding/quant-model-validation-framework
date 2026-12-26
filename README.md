# Quant Model Validation & Numerical Risk Simulation Framework

An offline, end-to-end **independent quant model validation framework** for derivatives, interest-rate models, Monte Carlo risk simulation, VaR/Expected Shortfall backtesting, numerical reliability, and model-risk governance artifacts.

This is a non-production research and validation project using public-data samples and synthetic portfolios. It uses synthetic portfolios by default, optional public-data sample files shaped after Federal Reserve H.15 Treasury-rate and FRED ICE BofA OAS-style data, and conservative claim boundaries.

## What this project demonstrates

- Model inventory and validation scope definition
- Black-Scholes, binomial tree, Monte Carlo option pricing, Heston simulation, Vasicek and CIR rate paths
- Independent benchmark comparison, no-arbitrage checks, Greeks validation, finite-difference tolerance tests
- Full-revaluation vs delta-gamma P&L, VaR, Expected Shortfall, stress loss
- 250-day rolling VaR backtesting with Kupiec and Christoffersen tests
- Public-data sample validation for Federal Reserve H.15-style Treasury rates and FRED ICE BofA OAS-style spread factors
- Subportfolio backtesting proxies for derivatives, rates, spread-risk, and aggregate portfolio P&L
- Regulatory-style mapping memo connecting VaR/ES/backtesting/assumption testing artifacts to market-risk model validation concepts
- Stressed-window VaR proxy using maximum rolling historical VaR window selection
- P&L attribution proxy comparing actual vs explained P&L and residual-risk budget

- APL/HPL backtesting proxy comparing actual P&L proxy against hypothetical/explained P&L proxy
- ES tail diagnostics comparing modeled ES to realized average tail losses
- FRTB-inspired liquidity-horizon ES proxy across derivatives, rates, spread-risk, and aggregate P&L proxies
- Stress scenario coverage and monotonicity checks for equity, volatility, and rate shocks
- Artifact manifest and run manifest for reproducibility and GitHub review
- Dockerfile for containerized local validation
- FRTB-inspired risk-factor modellability/data-sufficiency proxy for public-data samples
- Comparison of raw tolerance, residual-corrected tolerance and residual-corrected asymmetric gates
- Numerical reliability: Monte Carlo convergence, seed stability, tolerance gates, optional CPU/GPU consistency scaffold
- Specialty reliability layer: Validation Health Score, closed-form NumPy ridge residual error-correction challenger, asymmetric validation envelope
- Governance artifacts: validation memo, model card, known limitations, compensating controls, model-risk findings, release gate

## Pricing gate evaluation

The default run fits ridge on the first 56 synthetic options and evaluates on the remaining 24.
Both MAE and gate comparisons use only those 24 options. A reference risk is an original Monte Carlo
underprice greater than 3.2% of max(|Black-Scholes price|, 1). Each gate's false-pass rate divides the
number of reference risks it passes by all evaluation options. The release decision uses the final rate.

The sample run records 3/24 false passes for raw tolerance and 1/24 for the corrected asymmetric gate.
MAE rises from 0.2936 to 0.2974 after correction. The common threshold and small synthetic sample limit
the comparison to this diagnostic. Run `python scripts/run_ablation_study.py` to check the saved
case-level decisions against the pipeline summary and rebuild the table.

## Claim boundary

This is an offline/non-production validation framework using synthetic portfolios and public-data samples. It is not a bank trading-desk model, not a regulatory capital model, not FRTB-compliant, and does not use proprietary bank data.

## Run

Recommended Python: **3.11**. The GitHub Actions workflow uses Python 3.11 for reproducible CI validation.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
PYTHONDONTWRITEBYTECODE=1 python scripts/run_pipeline.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q
```

Or:

```bash
make validate
```

## Main outputs

After `python scripts/run_pipeline.py`, generated artifacts are saved under `outputs/` and `reports/`.

Key files:

- `outputs/model_inventory.csv`
- `outputs/benchmark_comparison.csv`
- `outputs/greeks_validation.csv`
- `outputs/convergence_summary.csv`
- `outputs/var_es_results.csv`
- `outputs/stress_loss_results.csv`
- `outputs/backtesting_exceptions.csv`
- `outputs/kupiec_christoffersen_results.csv`
- `outputs/assumption_sensitivity_matrix.csv`
- `outputs/validation_health_scores.csv`
- `outputs/model_risk_findings.csv`
- `outputs/baseline_vs_final_validation_summary.csv`
- `outputs/public_market_data_validation.csv`
- `outputs/subportfolio_backtesting_summary.csv`
- `outputs/regulatory_mapping_table.csv`
- `outputs/stressed_var_results.csv`
- `outputs/pnl_attribution_proxy_summary.csv`
- `outputs/apl_hpl_backtesting_comparison.csv`
- `outputs/es_tail_diagnostics.csv`
- `outputs/liquidity_horizon_es_proxy.csv`
- `outputs/stress_scenario_coverage.csv`
- `outputs/artifact_manifest.csv`
- `outputs/run_manifest.json`
- `outputs/risk_factor_modellability_proxy.csv`
- `reports/github_runnable_audit.md`
- `outputs/release_decision.json`
- `reports/public_market_data_validation_report.md`
- `reports/regulatory_mapping_memo.md`
- [Pricing gate metrics](reports/pricing_gate_metrics.md)
- `reports/model_risk_validation_memo.md`
- `reports/executive_summary.md`

## Optional dashboard

The dashboard dependencies are kept separate from the core validation dependencies so GitHub Actions and Docker validation stay lightweight.

```bash
pip install -r requirements-dashboard.txt
streamlit run src/dashboard/streamlit_app.py
```

## Docker run

```bash
docker build -t qmv-framework .
docker run --rm qmv-framework
```

## Technical report

[PDF, 6 pages](TECHNICAL_REPORT.pdf) · [LaTeX source](TECHNICAL_REPORT.tex) · [Short report](TECHNICAL_REPORT.md)
