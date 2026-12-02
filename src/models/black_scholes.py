import numpy as np
from scipy.stats import norm


def d1(S, K, T, r, sigma):
    S = np.asarray(S, dtype=float)
    return (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))


def d2(S, K, T, r, sigma):
    return d1(S, K, T, r, sigma) - sigma * np.sqrt(T)


def bs_call_price(S, K, T, r, sigma):
    D1 = d1(S, K, T, r, sigma)
    D2 = D1 - sigma * np.sqrt(T)
    return S * norm.cdf(D1) - K * np.exp(-r * T) * norm.cdf(D2)


def bs_call_greeks(S, K, T, r, sigma):
    D1 = d1(S, K, T, r, sigma)
    sqrt_t = np.sqrt(T)
    D2 = D1 - sigma * sqrt_t
    density_d1 = norm.pdf(D1)
    cdf_d2 = norm.cdf(D2)
    discount = np.exp(-r * T)
    delta = norm.cdf(D1)
    gamma = density_d1 / (S * sigma * sqrt_t)
    vega = S * density_d1 * sqrt_t
    theta = -(S * density_d1 * sigma) / (2 * sqrt_t) - r * K * discount * cdf_d2
    rho = K * T * discount * cdf_d2
    return {'delta': delta, 'gamma': gamma, 'vega': vega, 'theta': theta, 'rho': rho}
