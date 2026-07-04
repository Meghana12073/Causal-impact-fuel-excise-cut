# Causal Impact of the May 2022 Fuel Excise Duty Cut — Results

## Step 2 — Parallel Trends Check (pre-period only: Jan 2021 - May 2022)

```
variable                    coef   std err       t   p-value    [0.025    0.975]
--------------------------------------------------------------------------------
const                    94.6529    0.5214 181.532    0.0000   93.5881   95.7178
treated                   4.6882    0.8893   5.272    0.0000    2.8720    6.5045
time_idx (centered)       0.9407    0.1181   7.968    0.0000    0.6996    1.1818
treated x time_idx       -0.3042    0.1819  -1.672    0.1049   -0.6757    0.0673
--------------------------------------------------------------------------------
n = 34   R-squared = 0.7795   df resid = 30
```

**Interaction coefficient (treated x time_idx): -0.3042, p = 0.1049**

**Verdict:** PASS — no statistically significant pre-trend divergence (p > 0.05). Parallel trends assumption is reasonable; proceeding to DiD.

## Step 3 — Naive Before/After vs. Diff-in-Diff

**The naive (wrong) approach — what most fresher projects stop at:**

- Petrol consumption index, pre-period mean: 99.34
- Petrol consumption index, post-period mean: 113.79
- Naive 'effect': **+14.5%** (this number is confounded with the general post-COVID mobility recovery and normal seasonal demand growth — it is NOT a causal estimate)

**The Diff-in-Diff model (controls for the shared trend using CNG as control):**

```
variable                    coef   std err       t   p-value    [0.025    0.975]
--------------------------------------------------------------------------------
const                    94.6529    1.2746  74.263    0.0000   92.0842   97.2217
treated                   4.6882    1.6577   2.828    0.0070    1.3473    8.0292
post                      7.8899    1.9230   4.103    0.0002    4.0143   11.7655
treated_post (DiD estimate)    6.5546    2.4190   2.710    0.0096    1.6794   11.4299
--------------------------------------------------------------------------------
n = 48   R-squared = 0.6826   df resid = 44
```

**Causal estimate (treated_post coefficient): +6.55 index points (95% CI: 1.68 to 11.43), p = 0.0096**

This means: after netting out whatever CNG consumption did over the same window (the common trend), petrol consumption rose by an additional ~6.6 index points that can be attributed to the excise-duty-driven price cut — not to seasonality, festive demand, or the broader mobility recovery.