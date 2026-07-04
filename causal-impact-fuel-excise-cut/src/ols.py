"""
Minimal OLS regression with HC1 (heteroskedasticity-robust) standard errors.

Built from first principles with numpy/scipy instead of statsmodels so the
math behind the diff-in-diff estimator is fully transparent and auditable.

    y = X @ beta + epsilon

    beta_hat      = (X'X)^-1 X'y
    HC1 robust SE = sqrt(diag((n/(n-k)) * (X'X)^-1 X' diag(e^2) X (X'X)^-1))
"""
from __future__ import annotations
import numpy as np
from scipy import stats


class OLSResult:
    def __init__(self, params, se, t_vals, p_vals, ci_low, ci_high, r2, n, k, names):
        self.params = dict(zip(names, params))
        self.se = dict(zip(names, se))
        self.t_vals = dict(zip(names, t_vals))
        self.p_vals = dict(zip(names, p_vals))
        self.ci = {n_: (lo, hi) for n_, lo, hi in zip(names, ci_low, ci_high)}
        self.r2 = r2
        self.n = n
        self.k = k

    def summary(self) -> str:
        lines = []
        lines.append(f"{'variable':<22}{'coef':>10}{'std err':>10}{'t':>8}{'p-value':>10}{'[0.025':>10}{'0.975]':>10}")
        lines.append("-" * 80)
        for name in self.params:
            lo, hi = self.ci[name]
            lines.append(
                f"{name:<22}{self.params[name]:>10.4f}{self.se[name]:>10.4f}"
                f"{self.t_vals[name]:>8.3f}{self.p_vals[name]:>10.4f}{lo:>10.4f}{hi:>10.4f}"
            )
        lines.append("-" * 80)
        lines.append(f"n = {self.n}   R-squared = {self.r2:.4f}   df resid = {self.n - self.k}")
        return "\n".join(lines)


def ols_robust(X: np.ndarray, y: np.ndarray, names: list[str]) -> OLSResult:
    n, k = X.shape
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    resid = y - X @ beta

    # HC1 robust sandwich estimator
    meat = X.T @ np.diag(resid ** 2) @ X
    correction = n / (n - k)
    cov = correction * XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.diag(cov))

    t_vals = beta / se
    p_vals = 2 * (1 - stats.t.cdf(np.abs(t_vals), df=n - k))
    t_crit = stats.t.ppf(0.975, df=n - k)
    ci_low = beta - t_crit * se
    ci_high = beta + t_crit * se

    ss_res = np.sum(resid ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot

    return OLSResult(beta, se, t_vals, p_vals, ci_low, ci_high, r2, n, k, names)
