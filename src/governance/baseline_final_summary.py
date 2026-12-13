from pathlib import Path

import numpy as np
import pandas as pd

from numerical_reliability.tolerance_gates import apply_tolerance_gate


# Fixed original benchmark definition (0.08 / 2.5), independent of challenger decisions.
UNDERPRICING_LIMIT = 0.032


def measure_pricing_gates(benchmark_gated: pd.DataFrame, asym: pd.DataFrame) -> pd.DataFrame:
    """Measure all gates against the same uncorrected MC underpricing events."""
    base = benchmark_gated.set_index('option_id', verify_integrity=True)
    final = asym.set_index('option_id', verify_integrity=True)
    if 'split' in base:
        if not base['split'].isin(['train', 'evaluation']).all():
            raise ValueError("Unknown benchmark split")
        base = base.loc[base['split'].eq('evaluation')]
    if (base.empty or base.index.hasnans or final.index.hasnans
            or not base.index.symmetric_difference(final.index).empty):
        raise ValueError("Gates must cover exactly the same nonempty evaluation set")
    final = final.loc[base.index]
    for status in (base['gate'], final['asymmetric_status']):
        if not status.isin(['PASS', 'REVIEW', 'BLOCK']).all():
            raise ValueError("Unknown pricing gate status")
    if not np.isfinite(base[['mc_error', 'bs_price']].to_numpy()).all():
        raise ValueError("Expected finite reference prices and errors")
    reference = base['mc_error'] / base['bs_price'].abs().clip(lower=1.0)
    risky = reference < -UNDERPRICING_LIMIT
    corrected = apply_tolerance_gate(final['corrected_relative_error'].abs().to_frame(),
                                     error_col='corrected_relative_error')
    variants = {
        'baseline': base['gate'],
        'corrected_tolerance': corrected['gate'],
        'final': final['asymmetric_status'],
    }
    rows = []
    for variant, status in variants.items():
        passed = status.eq('PASS')
        false_pass = passed & risky
        rows.append({
            'framework_version': variant,
            'evaluation_cases': len(base),
            'risky_cases': int(risky.sum()),
            'pass_cases': int(passed.sum()),
            'review_cases': int(status.eq('REVIEW').sum()),
            'block_cases': int(status.eq('BLOCK').sum()),
            'false_pass_cases': int(false_pass.sum()),
            'false_pass_rate': float(false_pass.mean()),
        })
    scores = pd.DataFrame(rows).set_index('framework_version')
    baseline = scores.loc['baseline', 'false_pass_rate']
    scores['false_pass_reduction_vs_baseline_pct'] = (
        100 * (baseline - scores['false_pass_rate']) / baseline if baseline else np.nan
    )
    return scores


def build_baseline_vs_final_summary(benchmark_gated: pd.DataFrame, asym: pd.DataFrame,
                                    findings: pd.DataFrame, decision: dict) -> pd.DataFrame:
    scores = measure_pricing_gates(benchmark_gated, asym)
    base, final = scores.loc['baseline'], scores.loc['final']
    if decision['false_pass_rate'] != final['false_pass_rate']:
        raise ValueError("Release decision does not use the final measured false-pass rate")
    rows = [
        ('evaluation_cases', int(base['evaluation_cases']), 'Options excluded from ridge fitting. Denominator for both false-pass rates.'),
        ('baseline_risky_cases', int(base['risky_cases']), 'Uncorrected MC price below Black-Scholes by more than 3.2% of max(|BS|, 1).'),
        ('baseline_false_pass_cases', int(base['false_pass_cases']), 'Reference risks passed by the raw tolerance gate.'),
        ('final_false_pass_cases', int(final['false_pass_cases']), 'Same reference risks passed by the corrected asymmetric gate.'),
        ('baseline_false_pass_rate', base['false_pass_rate'], 'Baseline false passes per evaluation option.'),
        ('final_false_pass_rate', final['false_pass_rate'], 'Final false passes per evaluation option, used for release.'),
        ('relative_false_pass_reduction', final['false_pass_reduction_vs_baseline_pct'] / 100, 'Relative change against baseline. Undefined for a zero baseline.'),
        ('final_block_cases', int(final['block_cases']), 'Corrected asymmetric gate BLOCK cases.'),
        ('high_or_critical_findings', int(findings['severity'].isin(['HIGH', 'CRITICAL']).sum()), 'Findings requiring review or blocking release.'),
        ('final_release_decision', decision['release_decision'], 'Global decision using health, findings and measured final rate.'),
    ]
    return pd.DataFrame(rows, columns=['metric', 'value', 'interpretation'])


def write_ablation(scores: pd.DataFrame, root: Path) -> None:
    outputs, reports = root / "outputs", root / "reports"
    reports.mkdir(exist_ok=True, parents=True)
    scores.to_csv(outputs / "baseline_vs_enhanced_ablation.csv")
    report = [
        "# Pricing gate ablation",
        "",
        "All three gates score the same options excluded from ridge fitting.",
        "Baseline applies the symmetric tolerance to the raw error. Corrected tolerance applies it to the ridge residual.",
        "The final gate applies the asymmetric penalty using the sign of the residual.",
        "",
        "A false pass is a PASS on an original MC price more than 3.2% of max(|BS|, 1) below Black-Scholes.",
        "Rates divide by all evaluation options. Relative reduction is undefined when baseline has zero false passes.",
        "",
        scores.fillna("undefined").reset_index().to_markdown(index=False),
        "",
        "This synthetic comparison measures how often each gate overlooks original underpricing.",
        "The risk definition and the asymmetric rule share a threshold. The comparison cannot establish an independent risk reduction.",
        "Portfolio-level diagnostics and the release decision do not assign per-option decisions.",
    ]
    (reports / "baseline_vs_enhanced_ablation_report.md").write_text("\n".join(report), encoding="utf-8")
