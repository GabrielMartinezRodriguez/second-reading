"""
Study: A/B test of a new mobile-app onboarding feature on user engagement.
Method: Independent-samples t-test across 13 engagement metrics
        with Bonferroni correction for multiple comparisons.
"""
import numpy as np
from scipy import stats

np.random.seed(42)

n_per_group = 200  # users per condition

metric_names = [
    "session_duration_sec", "pages_viewed", "clicks", "scroll_depth_pct",
    "return_visits_7d", "feature_uses", "share_events", "notifications_opened",
    "items_saved", "search_queries", "video_plays", "checkout_starts",
    "time_to_first_action_sec",
]

control = {m: np.random.exponential(scale=10, size=n_per_group) for m in metric_names}
treatment = {m: np.random.exponential(scale=10, size=n_per_group) for m in metric_names}

n_tests = len(metric_names)
alpha_corrected = 0.05 / n_tests  # Bonferroni correction

print(f"Testing {n_tests} metrics; Bonferroni-corrected alpha = {alpha_corrected:.5f}")
print()

significant = []
for m in metric_names:
    t_stat, p = stats.ttest_ind(control[m], treatment[m])
    flag = " *" if p < alpha_corrected else ""
    print(f"  {m:30s}: t = {t_stat:6.3f}, p = {p:.4f}{flag}")
    if p < alpha_corrected:
        significant.append((m, t_stat, p))

print()
if significant:
    print(f"Conclusion: {len(significant)} metric(s) significant after Bonferroni correction.")
else:
    print(f"Conclusion: No engagement metric showed a significant difference after "
          f"correcting for {n_tests} comparisons (Bonferroni alpha = {alpha_corrected:.5f}).")
