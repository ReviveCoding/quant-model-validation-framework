import numpy as np
import pandas as pd
from risk.portfolio_var import historical_var_es


def stressed_var_window(pnl_series, window=250, alpha=0.99, stress_window=60):
    """Select a historical window with the largest rolling VaR and compute stressed VaR/ES.

    This is an educational/stress-diagnostic proxy, not a regulatory stressed-VaR model.
    Selecting by rolling VaR, rather than volatility alone, better aligns the proxy with tail-loss
    validation and avoids picking a volatile but non-tail-severe window.
    """
    pnl = pd.Series(np.asarray(pnl_series, dtype=float)).reset_index(drop=True)
    if len(pnl) < max(window, stress_window) + 5:
        raise ValueError("pnl_series must be longer than the VaR and stress windows")

    full_var, full_es = historical_var_es(pnl, alpha=alpha)
    losses = -pnl.to_numpy()
    start_index = 0
    stressed_var = float(np.quantile(losses[:stress_window], alpha))
    for start in range(1, len(pnl) - stress_window + 1):
        window_var = float(np.quantile(losses[start:start + stress_window], alpha))
        if window_var > stressed_var:
            stressed_var = window_var
            start_index = start

    selected = pnl.iloc[start_index:start_index + stress_window]
    selected_losses = losses[start_index:start_index + stress_window]
    tail = selected_losses[selected_losses >= stressed_var]
    stressed_es = float(tail.mean()) if len(tail) else stressed_var
    full_vol = float(pnl.std(ddof=1))
    multiplier = float(stressed_var / full_var) if full_var else np.nan
    status = 'REVIEW' if multiplier > 1.25 else 'PASS'
    return pd.DataFrame([{
        'method': 'max_rolling_var_stressed_window_proxy',
        'alpha': alpha,
        'stress_window_days': stress_window,
        'selected_start_index': start_index,
        'selected_end_index': start_index + stress_window - 1,
        'selected_window_observations': int(len(selected)),
        'selected_window_pnl_volatility': float(selected.std(ddof=1)),
        'full_sample_pnl_volatility': full_vol,
        'full_sample_var': float(full_var),
        'full_sample_es': float(full_es),
        'stressed_var': stressed_var,
        'stressed_es': stressed_es,
        'stressed_var_multiplier': multiplier,
        'stressed_es_multiplier': float(stressed_es / full_es) if full_es else np.nan,
        'selection_rule': 'maximum rolling historical VaR over candidate stress windows',
        'status': status,
        'claim_boundary': 'stressed-window proxy for validation; not a regulatory stressed-VaR model'
    }])
