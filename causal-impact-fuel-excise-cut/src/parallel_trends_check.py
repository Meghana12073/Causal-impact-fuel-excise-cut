"""
Step 2 — Test the parallel trends assumption BEFORE trusting the DiD estimate.

This is the step that separates a causal claim from a coincidence. If
petrol and CNG consumption were already diverging before the excise cut,
any "effect" we find after June 2022 could just be that pre-existing trend
continuing — not the policy.

Method: restrict to the pre-period (Jan 2021 - May 2022) and regress
consumption on treated x time_idx. If the interaction coefficient is not
statistically distinguishable from zero, the two series were trending
together before treatment -> parallel trends holds.
"""
import numpy as np
import pandas as pd
from data_prep import load_panel
from ols import ols_robust

OUT_PATH = "outputs/results_summary.md"


def check_parallel_trends(panel: pd.DataFrame) -> str:
    pre = panel[panel["post"] == 0].copy()
    pre["time_idx_c"] = pre["time_idx"] - pre["time_idx"].mean()  # center for interpretability
    pre["treated_time"] = pre["treated"] * pre["time_idx_c"]

    X = np.column_stack([
        np.ones(len(pre)),
        pre["treated"].values,
        pre["time_idx_c"].values,
        pre["treated_time"].values,
    ])
    y = pre["consumption_index"].values
    names = ["const", "treated", "time_idx (centered)", "treated x time_idx"]

    result = ols_robust(X, y, names)
    return result


if __name__ == "__main__":
    panel = load_panel()
    result = check_parallel_trends(panel)

    verdict_coef = result.params["treated x time_idx"]
    verdict_p = result.p_vals["treated x time_idx"]
    verdict = (
        "PASS — no statistically significant pre-trend divergence (p > 0.05). "
        "Parallel trends assumption is reasonable; proceeding to DiD."
        if verdict_p > 0.05 else
        "FAIL — pre-trends diverge significantly (p <= 0.05). "
        "A standard two-way DiD would be unreliable here; consider a "
        "trend-adjusted DiD or synthetic control instead."
    )

    report = [
        "## Step 2 — Parallel Trends Check (pre-period only: Jan 2021 - May 2022)\n",
        "```",
        result.summary(),
        "```\n",
        f"**Interaction coefficient (treated x time_idx): {verdict_coef:.4f}, p = {verdict_p:.4f}**\n",
        f"**Verdict:** {verdict}\n",
    ]

    print("\n".join(report))
    with open(OUT_PATH, "w") as f:
        f.write("# Causal Impact of the May 2022 Fuel Excise Duty Cut — Results\n\n")
        f.write("\n".join(report))
    print(f"\nAppended to {OUT_PATH}")
