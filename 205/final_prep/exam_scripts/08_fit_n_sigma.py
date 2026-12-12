# Estimate the path loss exponent n and sigma from measurements (least squares).
# Model: loss = LOSS_D0 + 10*n*log10(d/D0) + X_sigma
import math
# ===================== INPUTS: change these =====================
TX_DBM = 10.0
LOSS_D0 = 3.0            # path loss at the reference distance
D0 = 1.0                 # reference distance (use 1 if the model is just log10(d))
DISTANCES = [1.0, 10.0, 100.0, 1000.0]
RX_DBM = [6.0, -24.0, -54.0, -91.0]
# ================================================================

sum_xy = 0.0
sum_xx = 0.0
x_values = []
y_values = []
for index in range(len(DISTANCES)):
    x = math.log10(DISTANCES[index] / D0)
    y = (TX_DBM - RX_DBM[index]) - LOSS_D0
    x_values.append(x)
    y_values.append(y)
    sum_xy = sum_xy + x * y
    sum_xx = sum_xx + x * x
    print("d = %-8g x = log10(d/d0) = %.3f   y = loss - loss(d0) = %.2f" % (DISTANCES[index], x, y))

ten_n = sum_xy / sum_xx
n = ten_n / 10.0
print("10n = sum(xy)/sum(x^2) = %.3f / %.3f  ->  n = %.3f" % (sum_xy, sum_xx, n))

sse = 0.0
for index in range(len(x_values)):
    error = y_values[index] - ten_n * x_values[index]
    sse = sse + error * error
    print("  error %d = %.3f" % (index + 1, error))
k = len(x_values)
sigma_k = math.sqrt(sse / k)
sigma_k1 = math.sqrt(sse / (k - 1))

print("SSE = %.3f" % sse)
print("ANSWER n = %.3f, sigma = %.3f  (divide by k)" % (n, sigma_k))
print("       sigma = %.3f if dividing by k-1" % sigma_k1)
print("Pick the option closest in n.")
