# Executive Summary

Generated: 2026-12-13

## Purpose

This offline framework validates pricing/rates/risk models using benchmark comparison, backtesting, numerical reliability checks, and model-risk governance artifacts.

## Final decision

{'release_decision': 'PASS', 'validation_health_score': 92.0, 'critical_findings': 0, 'high_findings': 0, 'false_pass_rate': 0.041666666666666664, 'claim_boundary': 'offline synthetic/public-data-sample independent validation framework; non-production; not regulatory-capital compliant'}

## Key metrics

Historical VaR99=24,056.41; Historical ES99=28,054.33; stressed VaR multiplier=1.15; PLA proxy correlation=0.929; APL/HPL corr=0.929; LH-ES component sum=50,696.34; baseline false-pass rate=0.125; final false-pass rate=0.042; relative false-pass reduction=66.7%; release=PASS.

## Interpreting the pricing comparison

The pricing comparison uses held-out synthetic options. Read the [false-pass counts and MAE](pricing_gate_metrics.md) together. A lower false-pass rate can coincide with higher mean absolute error.
