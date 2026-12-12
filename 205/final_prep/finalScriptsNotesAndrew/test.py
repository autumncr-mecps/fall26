import math
import numpy as np
from scipy import stats
from scipy.optimize import minimize_scalar

y = np.array([6, -24.0, -54.0, -91.0])
c = np.array([0, 10.0, 20.0, 30.0])

#y = np.array([-15.0, -21.0, -36.0])
#c = np.array([6.98, 10.0, 14.7])

# Numerical optimization
def mse(n):
    preds = 7.0 - c * n
    return np.mean((preds - y) ** 2)

res = minimize_scalar(mse)

print(f"Optimal n: {res.x:.6f}")
print(f"Minimum MSE: {res.fun:.6f}")
print(f"Predictions: {7.0 - c * res.x}")

errs = np.array([0.0, 0.0, 0.0, 0.0])
for i in range(len(y)):
  prediction = 7 - (c[i] * res.x)
  errs[i] = (y[i] - prediction)**2

print(f"estimated qsigma: {(sum(errs)/4) ** 0.5}")

# math.log10(x)
# q function
# q = stats.norm.cdf(0.01)
# inverse Q function
# print(stats.norm.ppf(0.95))

def q_function(x):
    return 0.5 * math.erfc(x / math.sqrt(2.0))
print(q_function(1.993))

