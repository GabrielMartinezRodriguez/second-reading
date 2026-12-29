"""
Study: Efficacy of a 12-week weight-loss intervention in overweight adults.
Method: Compare baseline and follow-up BMI; analysis restricted to
        participants who completed all assessments.
"""
import numpy as np
from scipy import stats

np.random.seed(42)

n_enrolled = 200  # participants randomised

# Baseline BMI (overweight/obese population)
bmi_baseline = np.random.normal(loc=32, scale=4, size=n_enrolled)

# True intervention effect: –1.5 BMI units on average
true_effect = -1.5
noise = np.random.randn(n_enrolled) * 2.0
bmi_followup = bmi_baseline + true_effect + noise

# 20% dropout — participants who drop out tend to be heavier (informative)
dropout_prob = 0.10 + 0.02 * (bmi_baseline - bmi_baseline.mean()) / bmi_baseline.std()
dropout_prob = np.clip(dropout_prob, 0, 1)
dropped = np.random.rand(n_enrolled) < dropout_prob
bmi_followup[dropped] = np.nan  # outcome missing for dropouts

# Analyse completers only (survivorship bias)
completers = ~dropped
bmi_base_c = bmi_baseline[completers]
bmi_fu_c   = bmi_followup[completers]

change = bmi_fu_c - bmi_base_c
t_stat, p = stats.ttest_1samp(change, popmean=0)

print(f"Enrolled: {n_enrolled}  |  Completers: {completers.sum()}  |  "
      f"Dropouts: {dropped.sum()}")
print(f"Mean BMI change (completers): {change.mean():.2f} units")
print(f"One-sample t-test: t = {t_stat:.3f}, p = {p:.4f}")
print(f"Conclusion: Among completers, the intervention reduced BMI by "
      f"{abs(change.mean()):.2f} units (p = {p:.4f}).")
