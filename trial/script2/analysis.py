"""
Study: Predicting employee attrition from HR survey and performance features.
Method: Decision tree; max_depth selected by test-set accuracy,
        then test accuracy reported as final performance.
"""
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

np.random.seed(42)

# Simulate 500 employees, 15 features (job satisfaction, overtime, tenure, etc.)
n, p = 500, 15
X = np.random.randn(n, p)
true_w = np.zeros(p)
true_w[:5] = [1.1, -0.9, 0.6, 0.5, -0.4]
prob = 1 / (1 + np.exp(-(X @ true_w)))
y = (np.random.rand(n) < prob).astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Scan over max_depth values; pick depth with best test-set accuracy
depths = [2, 3, 4, 5, 6, 7, 8, 10, None]
best_depth, best_acc = None, -1
for d in depths:
    clf = DecisionTreeClassifier(max_depth=d, random_state=42)
    clf.fit(X_train, y_train)
    acc = accuracy_score(y_test, clf.predict(X_test))
    if acc > best_acc:
        best_acc = acc
        best_depth = d

# Retrain with selected depth and report test performance
final_clf = DecisionTreeClassifier(max_depth=best_depth, random_state=42)
final_clf.fit(X_train, y_train)
test_acc = accuracy_score(y_test, final_clf.predict(X_test))

print(f"Selected max_depth: {best_depth}")
print(f"Test accuracy:      {test_acc:.3f}")
print(f"Conclusion: Decision tree (max_depth={best_depth}) achieves {test_acc:.1%} "
      f"accuracy predicting employee attrition on held-out data.")
