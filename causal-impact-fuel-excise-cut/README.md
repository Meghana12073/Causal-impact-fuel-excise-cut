# Did the Fuel Excise Duty Cut Actually Work? A Causal Inference Study

**Most analyst portfolios show a before/after chart and call it "impact." This project shows why that's wrong, and what to do instead.**

On **21 May 2022**, the Government of India cut central excise duty on petrol by ₹8/litre and diesel by ₹6/litre — one of the largest single fuel tax cuts in recent Indian history, aimed at cooling inflation. Delhi retail petrol prices dropped from ~₹105.4/litre to ~₹96.7/litre overnight.

Did it actually change consumer behavior — or would consumption have risen anyway, just from the post-COVID mobility recovery and normal seasonal demand? A naive before/after comparison can't answer that. This project uses a **Difference-in-Differences (DiD)** design to isolate the causal effect.

---

## The core idea

| | Before cut | After cut |
|---|---|---|
| **Petrol** (treated) | baseline | baseline + *policy effect* + shared trend |
| **CNG** (control, unaffected by this cut) | baseline | baseline + shared trend only |

CNG is a close substitute automotive fuel that was **not** part of this excise cut — and if anything, CNG got *more expensive* over the same window due to rising global gas prices. Subtracting CNG's change from petrol's change cancels out whatever both fuels had in common (seasonality, festive demand, general mobility recovery), leaving only the part attributable to the excise cut. That subtraction is the entire logic of DiD, and it's the step a naive analysis skips.

## What this project does differently from a typical fresher project

1. **Tests the parallel trends assumption before trusting the result** — if petrol and CNG were already diverging before the policy, any "effect" afterward could just be that pre-existing trend continuing, not the policy. Most portfolios never check this.
2. **Reports the naive (wrong) number alongside the causal one**, so the gap between "correlation" and "causation" is visible, not just asserted.
3. **Uses a hand-rolled OLS estimator with HC1 robust standard errors** (`src/ols.py`) built from the underlying linear algebra rather than a one-line library call — because a recruiter can ask "what does the standard error actually mean here" and the code should be able to answer.
4. **Reports a confidence interval, not just a point estimate.**

## Results

| Approach | Estimated effect | Honest interpretation |
|---|---|---|
| Naive before/after (petrol only) | **+14.5%** | Confounded — includes seasonal demand growth and general recovery, not just the policy |
| Diff-in-Diff (petrol vs. CNG control) | **+6.55 index points** (95% CI: 1.68 to 11.43, p = 0.0096) | The portion of the change that survives after netting out the shared trend — the actual causal estimate |

Parallel trends check on the pre-period (Jan 2021–May 2022): the treated × time interaction is **not** statistically significant (p = 0.105) — the two series were moving together before the policy, so the DiD design is credible here.

Full regression tables: [`outputs/results_summary.md`](outputs/results_summary.md)

![Diff-in-diff effect](outputs/figures/diff_in_diff_effect.png)
![Raw trends](outputs/figures/raw_trends.png)

## ⚠️ A note on the data — read this before you present this project

The `data/raw/fuel_prices_monthly.csv` file in this repo is a **small illustrative panel**, not an official PPAC/NPCI export. Retail petrol prices in it are anchored to real, widely reported Delhi pump prices around the May 2022 cut; the consumption index is a constructed illustrative series, not official government consumption data (real granular monthly consumption panels sit behind login-gated portals on data.gov.in / PPAC and weren't accessible from this build environment).

**Before you claim these exact numbers in an interview or on a resume bullet, swap in the real series.** The entire point of this repo is that the *pipeline* (parallel-trends check → DiD → robust inference) is real, reusable, and correct — plug in verified data and the same code gives you a defensible result. Good sources for the real thing:
- [PPAC monthly consumption reports](https://ppac.gov.in/consumption/products-wise) (petrol/diesel/CNG, state and India level)
- [data.gov.in — Monthly Consumption of Petroleum Products](https://www.data.gov.in/resource/monthly-consumption-petroleum-products)
- [NPCI / RBI DBIE](https://dbie.rbi.org.in/) if you want a digital-payments version of this same design instead of fuel

This is the same discipline the source material for this project explicitly calls out: *don't fabricate the numbers in your resume bullets — run the real analysis first, then write the line from the real result.*

## Repo structure
```
├── data/
│   ├── raw/fuel_prices_monthly.csv       # illustrative panel (see note above)
│   └── processed/panel.csv               # reshaped panel with treatment/post flags
├── src/
│   ├── ols.py                            # OLS + HC1 robust SE, from scratch
│   ├── data_prep.py                      # load, reshape, flag treatment/post
│   ├── parallel_trends_check.py          # pre-period interaction test
│   ├── diff_in_diff_model.py             # naive vs. DiD estimate
│   └── visualize.py                      # charts
├── outputs/
│   ├── figures/                          # raw_trends.png, diff_in_diff_effect.png
│   └── results_summary.md                # full regression output
└── requirements.txt
```

## How to run
```bash
pip install -r requirements.txt
cd src
python data_prep.py
python parallel_trends_check.py
python diff_in_diff_model.py
python visualize.py
```

## Methodology notes
- **Model:** `consumption_index ~ treated + post + treated:post`, OLS with HC1 heteroskedasticity-robust standard errors.
- **Identifying assumption:** parallel trends — absent the policy, petrol and CNG consumption would have evolved in parallel. Tested explicitly in `parallel_trends_check.py`, not assumed.
- **Threats to validity worth naming out loud (a rigorous analyst always does this):** CNG isn't a perfect control — it's a substitute good, so some of petrol's gain could be cross-substitution *away* from CNG rather than new demand, which would show up as CNG's post-period trend understating the true counterfactual and *overstating* the DiD estimate. A stronger design would add a second control unaffected by cross-substitution (e.g., diesel used mainly by non-passenger freight, or a matched international comparison), or run a robustness check with different control choices.
- **Why DiD over a plain time-series break test:** a plain pre/post break in petrol alone can't separate "the policy worked" from "everything was recovering anyway." The control group is what makes the estimate causal rather than descriptive.

---
*Built as a portfolio project to demonstrate causal inference methodology (DiD, parallel-trends validation, robust inference) beyond standard classification/regression fresher projects.*
