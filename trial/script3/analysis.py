"""
Study: Effect of a peer-tutoring intervention on maths test scores in
       secondary school students.
Method: Average test score per class, then compare class-level means between
        conditions (correct unit of analysis: the class, not the student).
"""
import numpy as np
from scipy import stats

np.random.seed(42)

n_classes_per_group = 10   # classes per condition
n_students_per_class = 25  # students per class

# Class-level random effect
control_class_means      = np.random.normal(loc=65, scale=6, size=n_classes_per_group)
intervention_class_means = np.random.normal(loc=68, scale=6, size=n_classes_per_group)

# Compute class-average scores (correct aggregation)
control_class_avgs      = []
intervention_class_avgs = []
for i in range(n_classes_per_group):
    ctrl_students = np.random.normal(
        loc=control_class_means[i], scale=8, size=n_students_per_class
    )
    int_students = np.random.normal(
        loc=intervention_class_means[i], scale=8, size=n_students_per_class
    )
    control_class_avgs.append(ctrl_students.mean())
    intervention_class_avgs.append(int_students.mean())

control_class_avgs      = np.array(control_class_avgs)
intervention_class_avgs = np.array(intervention_class_avgs)

# Correct unit of analysis: class means (n=10 per group)
t_stat, p_value = stats.ttest_ind(control_class_avgs, intervention_class_avgs)

print(f"Control      ({n_classes_per_group} classes, {n_students_per_class} students/class): "
      f"class mean = {control_class_avgs.mean():.1f} ± {control_class_avgs.std():.1f}")
print(f"Intervention ({n_classes_per_group} classes, {n_students_per_class} students/class): "
      f"class mean = {intervention_class_avgs.mean():.1f} ± {intervention_class_avgs.std():.1f}")
print(f"t-test on class means (n={n_classes_per_group}/group): "
      f"t = {t_stat:.3f}, p = {p_value:.4f}")
if p_value < 0.05:
    print(f"Conclusion: The peer-tutoring intervention significantly improved "
          f"maths scores (t({2*n_classes_per_group-2}) = {t_stat:.3f}, "
          f"p = {p_value:.4f}, n = {n_classes_per_group} classes per group).")
else:
    print(f"Conclusion: No significant effect of peer tutoring on maths scores "
          f"(t({2*n_classes_per_group-2}) = {t_stat:.3f}, p = {p_value:.4f}, "
          f"n = {n_classes_per_group} classes per group).")
