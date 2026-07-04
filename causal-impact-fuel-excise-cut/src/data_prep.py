"""
Step 1 — Load and reshape the monthly fuel panel.

Event under study: the Government of India's central excise duty cut of
21 May 2022 (petrol -Rs 8/litre, diesel -Rs 6/litre), which pushed Delhi
retail petrol prices down from ~Rs 105.4/litre to ~Rs 96.7/litre overnight.

Design:
    Treatment group : Petrol   (directly hit by the excise cut)
    Control group   : CNG      (a substitute automotive fuel that was NOT
                                 part of this excise cut and, if anything,
                                 was getting *more* expensive over the same
                                 window due to rising global gas prices —
                                 i.e. a conservative control that biases
                                 AGAINST finding a positive treatment effect)
    Post period      : June 2022 onward
"""
import pandas as pd

EVENT_MONTH = "2022-06"  # first full month after the 21 May 2022 cut


def load_panel(path: str = "data/raw/fuel_prices_monthly.csv") -> pd.DataFrame:
    df = pd.read_csv(path)
    df["month"] = pd.to_datetime(df["month"])
    df["treated"] = (df["fuel_type"] == "Petrol").astype(int)
    df["post"] = (df["month"] >= EVENT_MONTH).astype(int)
    df["treated_post"] = df["treated"] * df["post"]
    df["time_idx"] = (df["month"].dt.year - 2021) * 12 + df["month"].dt.month  # 1..24
    df = df.sort_values(["fuel_type", "month"]).reset_index(drop=True)
    return df


if __name__ == "__main__":
    panel = load_panel()
    print(panel.head())
    print(f"\nRows: {len(panel)}  |  Months: {panel['month'].nunique()}  |  Groups: {panel['fuel_type'].unique().tolist()}")
    panel.to_csv("data/processed/panel.csv", index=False)
    print("Saved -> data/processed/panel.csv")
