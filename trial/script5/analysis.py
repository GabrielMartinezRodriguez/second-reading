"""
Study: Comparing hospital length-of-stay between two treatment groups.
Method: Independent samples t-test.
"""
import numpy as np
from scipy import stats

np.random.seed(42)

# Length-of-stay data is typically right-skewed (lognormal)
# Group A: standard care, Group B: new intervention
n_a, n_b = 60, 55
group_a = np.random.lognormal(mean=2.0, sigma=0.8, size=n_a)
group_b = np.random.lognormal(mean=1.8, sigma=0.9, size=n_b)

# Compare groups using t-test
t_stat, p_value = stats.ttest_ind(group_a, group_b)

print(f"Group A (standard): mean = {np.mean(group_a):.1f} days, "
      f"median = {np.median(group_a):.1f} days, n = {n_a}")
print(f"Group B (new tx):    mean = {np.mean(group_b):.1f} days, "
      f"median = {np.median(group_b):.1f} days, n = {n_b}")
print(f"t-test: t = {t_stat:.3f}, p = {p_value:.4f}")
if p_value < 0.05:
    print(f"Conclusion: Significant difference in length-of-stay (p = {p_value:.4f}).")
else:
    print(f"Conclusion: No significant difference (p = {p_value:.4f}).")
