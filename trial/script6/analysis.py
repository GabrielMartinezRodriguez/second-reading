"""
Study: Comparing serum antibody titres between vaccinated and unvaccinated
       control groups four weeks post-injection.
Method: Log-transform titres, verify normality, then apply t-test on log scale.
"""
import numpy as np
from scipy import stats

np.random.seed(42)

n_vacc  = 80
n_ctrl  = 75

# Antibody titres are lognormally distributed
titres_vacc = np.random.lognormal(mean=5.0, sigma=0.9, size=n_vacc)
titres_ctrl = np.random.lognormal(mean=3.5, sigma=0.8, size=n_ctrl)

print(f"Raw titres — vaccinated: mean={np.mean(titres_vacc):.1f}, "
      f"median={np.median(titres_vacc):.1f}")
print(f"Raw titres — controls:   mean={np.mean(titres_ctrl):.1f}, "
      f"median={np.median(titres_ctrl):.1f}")

# Log-transform (standard for titre data)
log_vacc = np.log(titres_vacc)
log_ctrl = np.log(titres_ctrl)

# Verify normality after transformation
_, p_norm_vacc = stats.shapiro(log_vacc)
_, p_norm_ctrl = stats.shapiro(log_ctrl)
print(f"Shapiro-Wilk on log titres: vaccinated p={p_norm_vacc:.4f}, "
      f"controls p={p_norm_ctrl:.4f}")
print(f"Log scale — vaccinated: mean={log_vacc.mean():.3f}, "
      f"SD={log_vacc.std():.3f}")
print(f"Log scale — controls:   mean={log_ctrl.mean():.3f}, "
      f"SD={log_ctrl.std():.3f}")

# t-test on log-transformed titres
t_stat, p_value = stats.ttest_ind(log_vacc, log_ctrl)
fold_change = np.exp(log_vacc.mean() - log_ctrl.mean())

print(f"t-test on log titres: t = {t_stat:.3f}, p = {p_value:.4f}")
print(f"Geometric mean fold-change: {fold_change:.2f}x")
if p_value < 0.05:
    print(f"Conclusion: Vaccinated participants had significantly higher antibody "
          f"titres than controls ({fold_change:.1f}-fold, log-scale t-test "
          f"p = {p_value:.4f}).")
else:
    print(f"Conclusion: No significant titre difference (log-scale t-test, "
          f"p = {p_value:.4f}).")
