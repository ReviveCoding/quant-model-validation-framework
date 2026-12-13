import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from governance.baseline_final_summary import build_baseline_vs_final_summary, measure_pricing_gates
from governance.release_gate import release_decision
from numerical_reliability.tolerance_gates import apply_tolerance_gate
from specialty.asymmetric_validation_envelope import asymmetric_envelope
from specialty.residual_error_correction import residual_error_correction


def test_challenger_never_fits_or_scores_on_the_wrong_partition():
    # Constant training target gives a known ridge intercept. The holdout reverses sign.
    raw = pd.DataFrame({
        'option_id': range(10), 'moneyness': 1., 'T': 1., 'sigma': .2, 'r': .01,
        'bs_price': 1., 'mc_error': [.07] * 7 + [.02] * 3,
    })
    detail, summary = residual_error_correction(raw)
    assert detail['option_id'].tolist() == [7, 8, 9]
    assert detail['corrected_risk_underestimation'].all()
    assert summary.loc[0, 'baseline_mae'] == pytest.approx(.02)
    assert summary.loc[0, 'corrected_mae'] == pytest.approx(.05)
    raw.loc[7:, 'mc_error'] = 100
    changed, _ = residual_error_correction(raw)
    np.testing.assert_allclose(detail['residual_correction'], changed['residual_correction'])
    raw.loc[9, 'option_id'] = 0
    with pytest.raises(ValueError):
        residual_error_correction(raw)


def test_false_pass_uses_fixed_raw_risks_and_matches_option_ids():
    raw = pd.DataFrame({
        'option_id': ['train', 'a', 'b', 'c', 'd'],
        'split': ['train'] + ['evaluation'] * 4,
        'bs_price': [1., 1., 2., 1., 1.],
        'mc_error': [-.04, -.04, -.08, -.032, .04], 'gate': 'PASS',
    })
    corrected = pd.DataFrame({
        'option_id': ['d', 'b', 'a', 'c'],
        'corrected_relative_error': [.02, -.04, .01, -.09],
        'corrected_risk_underestimation': [False, True, False, True],
    })
    final = asymmetric_envelope(corrected, 'corrected_relative_error', 'corrected_risk_underestimation')
    scores = measure_pricing_gates(raw, final)
    assert scores['false_pass_cases'].tolist() == [2, 2, 1]
    assert scores['false_pass_rate'].tolist() == [.5, .5, .25]
    assert scores['false_pass_reduction_vs_baseline_pct'].tolist() == [0., 0., 50.]
    findings = pd.DataFrame({'severity': ['LOW']})
    decision = release_decision(92, findings, scores.loc['final', 'false_pass_rate'])
    assert decision['release_decision'] == 'BLOCK'
    summary = build_baseline_vs_final_summary(raw, final, findings, decision).set_index('metric')
    assert summary.loc['final_false_pass_rate', 'value'] == decision['false_pass_rate']
    with pytest.raises(ValueError, match='Release'):
        build_baseline_vs_final_summary(raw, final, findings, {**decision, 'false_pass_rate': 0})
    with pytest.raises(ValueError, match='evaluation set'):
        measure_pricing_gates(raw, final.iloc[:-1])
    raw.loc[raw.option_id.isin(['a', 'b']), 'gate'] = 'REVIEW'
    scores = measure_pricing_gates(raw, final)
    assert scores.loc['final', 'false_pass_rate'] == .25
    assert scores['false_pass_reduction_vs_baseline_pct'].isna().all()


@pytest.mark.parametrize('value', [np.nan, np.inf, -np.inf])
def test_nonfinite_inputs_cannot_pass(value):
    with pytest.raises(ValueError):
        release_decision(92, pd.DataFrame({'severity': ['LOW']}), value)
    with pytest.raises(ValueError):
        apply_tolerance_gate(pd.DataFrame({'abs_error': [value]}))
    with pytest.raises(ValueError):
        asymmetric_envelope(pd.DataFrame({'mc_error': [value], 'risk_underestimation': [False]}))


def test_saved_ablation_and_replay_inputs_are_consistent():
    output = Path(__file__).resolve().parents[1] / 'outputs'
    benchmark = pd.read_csv(output / 'benchmark_comparison.csv')
    final = pd.read_csv(output / 'asymmetric_validation_envelope.csv')
    assert (final['corrected_risk_underestimation'] == final['corrected_error'].lt(0)).all()
    expected = measure_pricing_gates(benchmark, final)
    actual = pd.read_csv(output / 'baseline_vs_enhanced_ablation.csv', index_col='framework_version')
    pd.testing.assert_frame_equal(expected, actual)
    decision = json.loads((output / 'release_decision.json').read_text())
    assert expected.loc['final', 'false_pass_rate'] == decision['false_pass_rate']
