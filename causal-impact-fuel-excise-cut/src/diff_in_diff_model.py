"""
Step 3 — Estimate the causal effect with a two-way Difference-in-Differences model.

    consumption_index = b0 + b1*treated + b2*post + b3*(treated x post) + e

    b3 (treated_post) IS the causal estimate: how much MORE petrol
    consumption changed after June 2022, relative to how CNG consumption
    changed over the same window. Everything both fuels have in common
    (seasonality, general mobility recovery post-COVID, festive demand,
    fuel price inflation broadly) cancels out in the subtraction. That is
    the entire point of DiD versus a naive "before vs after" comparison.
"""
import numpy as np
import pandas as pd
from data_prep import load_panel
from ols import ols_robust

OUT_PATH = "outputs/results_summary.md"


def naive_before_after(panel: pd.DataFrame) -> dict:
    """The mistake almost every fresher project makes: ignore the control group."""
    petrol = panel[panel["fuel_type"] == "Petrol"]
    pre_mean = petrol[petrol["post"] == 0]["consumption_index"].mean()
    post_mean = petrol[petrol["post"] == 1]["consumption_index"].mean()
    return {
        "pre_mean": pre_mean,
        "post_mean": post_mean,
        "naive_effect_pct": (post_mean - pre_mean) / pre_mean * 100,
    }


def run_did(panel: pd.DataFrame):
    X = np.column_stack([
        np.ones(len(panel)),
        panel["treated"].values,
        panel["post"].values,
        panel["treated_post"].values,
    ])
    y = panel["consumption_index"].values
    names = ["const", "treated", "post", "treated_post (DiD estimate)"]
    return ols_robust(X, y, names)


if __name__ == "__main__":
    panel = load_panel()

    naive = naive_before_after(panel)
    did = run_did(panel)

    did_effect = did.params["treated_post (DiD estimate)"]
    did_p = did.p_vals["treated_post (DiD estimate)"]
    did_ci = did.ci["treated_post (DiD estimate)"]

    report = [
        "\n## Step 3 — Naive Before/After vs. Diff-in-Diff\n",
        "**The naive (wrong) approach — what most fresher projects stop at:**\n",
        f"- Petrol consumption index, pre-period mean: {naive['pre_mean']:.2f}",
        f"- Petrol consumption index, post-period mean: {naive['post_mean']:.2f}",
        f"- Naive 'effect': **{naive['naive_effect_pct']:+.1f}%** "
        f"(this number is confounded with the general post-COVID mobility "
        f"recovery and normal seasonal demand growth — it is NOT a causal estimate)\n",
        "**The Diff-in-Diff model (controls for the shared trend using CNG as control):**\n",
        "```",
        did.summary(),
        "```\n",
        f"**Causal estimate (treated_post coefficient): {did_effect:+.2f} index points "
        f"(95% CI: {did_ci[0]:.2f} to {did_ci[1]:.2f}), p = {did_p:.4f}**\n",
        (
            "This means: after netting out whatever CNG consumption did over the same "
            "window (the common trend), petrol consumption rose by an additional "
            f"~{did_effect:.1f} index points that can be attributed to the excise-duty-driven "
            "price cut — not to seasonality, festive demand, or the broader mobility recovery."
            if did_p < 0.05 else
            "The interaction term is not statistically significant at the 5% level, so on this "
            "(illustrative) dataset we cannot confidently distinguish the treatment effect from "
            "zero — the honest conclusion a rigorous analyst reports, rather than overstating it."
        ),
    ]

    print("\n".join(report))
    with open(OUT_PATH, "a") as f:
        f.write("\n".join(report))
    print(f"\nAppended to {OUT_PATH}")
