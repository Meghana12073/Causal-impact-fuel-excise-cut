"""
Step 4 — Visualize the raw trends and the DiD counterfactual.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from data_prep import load_panel, EVENT_MONTH

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#333333",
    "font.size": 11,
    "axes.grid": True,
    "grid.alpha": 0.25,
})

COLORS = {"Petrol": "#d62728", "CNG": "#1f77b4"}


def plot_raw_trends(panel: pd.DataFrame, out_path: str):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 8), sharex=True)
    event_date = pd.Timestamp(EVENT_MONTH)

    for fuel, color in COLORS.items():
        sub = panel[panel["fuel_type"] == fuel]
        ax1.plot(sub["month"], sub["retail_price_rs"], marker="o", ms=3, color=color, label=fuel)
        ax2.plot(sub["month"], sub["consumption_index"], marker="o", ms=3, color=color, label=fuel)

    for ax in (ax1, ax2):
        ax.axvline(event_date, color="black", linestyle="--", linewidth=1, alpha=0.7)
        ax.legend(frameon=False)

    ax1.text(event_date, ax1.get_ylim()[1] * 0.98, "  21 May 2022\n  excise cut",
              fontsize=9, va="top", ha="left")
    ax1.set_ylabel("Retail price (Rs/litre or kg)")
    ax1.set_title("Retail Price: Petrol vs. CNG (Delhi)", fontsize=12, fontweight="bold")
    ax2.set_ylabel("Consumption index")
    ax2.set_title("Consumption Index: Petrol vs. CNG", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Month")

    fig.suptitle("Raw Trends — Treatment (Petrol) vs. Control (CNG)", fontsize=13, fontweight="bold", y=1.0)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"Saved -> {out_path}")


def plot_did_intuition(panel: pd.DataFrame, out_path: str):
    """Classic DiD visual: actual treated line vs. its implied counterfactual."""
    event_date = pd.Timestamp(EVENT_MONTH)
    petrol = panel[panel["fuel_type"] == "Petrol"].set_index("month")["consumption_index"]
    cng = panel[panel["fuel_type"] == "CNG"].set_index("month")["consumption_index"]

    pre_petrol_mean = petrol[petrol.index < event_date].mean()
    pre_cng_mean = cng[cng.index < event_date].mean()
    cng_post_change = cng[cng.index >= event_date] - pre_cng_mean
    counterfactual = pre_petrol_mean + cng_post_change  # petrol had it followed CNG's post-period path

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(petrol.index, petrol.values, color=COLORS["Petrol"], marker="o", ms=4, label="Petrol (actual)")
    ax.plot(counterfactual.index, counterfactual.values, color=COLORS["Petrol"],
            linestyle=":", marker="o", ms=4, alpha=0.8, label="Petrol (counterfactual, no excise cut)")
    ax.plot(cng.index, cng.values, color=COLORS["CNG"], marker="o", ms=4, alpha=0.6, label="CNG (control)")
    ax.axvline(event_date, color="black", linestyle="--", linewidth=1)
    ax.fill_between(counterfactual.index, counterfactual.values,
                     petrol[petrol.index >= event_date].values,
                     color=COLORS["Petrol"], alpha=0.12, label="Estimated causal effect")

    ax.set_title("Diff-in-Diff: Actual vs. Counterfactual Petrol Consumption", fontsize=12, fontweight="bold")
    ax.set_ylabel("Consumption index")
    ax.set_xlabel("Month")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"Saved -> {out_path}")


if __name__ == "__main__":
    panel = load_panel()
    plot_raw_trends(panel, "outputs/figures/raw_trends.png")
    plot_did_intuition(panel, "outputs/figures/diff_in_diff_effect.png")
