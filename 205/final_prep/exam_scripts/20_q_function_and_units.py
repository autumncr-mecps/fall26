# Q-function, inverse Q, and power conversions.
import math
# ===================== INPUTS: change these =====================
Z_VALUES = [1.28, 1.6, 1.645]        # Q(z) for each
PROBABILITIES = [0.10, 0.05, 0.01]   # z where Q(z) = p
WATTS = [20.0, 10.0]                 # to dBm
DBM = [43.01, -95.0]                 # to watts
# ================================================================


def q_function(x):
    return 0.5 * math.erfc(x / math.sqrt(2.0))


for index in range(len(Z_VALUES)):
    z = Z_VALUES[index]
    print("Q(%g) = %.5f" % (z, q_function(z)))

for index in range(len(PROBABILITIES)):
    target = PROBABILITIES[index]
    low = -10.0
    high = 10.0
    for step in range(200):
        middle = (low + high) / 2.0
        if q_function(middle) > target:
            low = middle
        else:
            high = middle
    print("Q(z) = %g  ->  z = %.4f" % (target, (low + high) / 2.0))

for index in range(len(WATTS)):
    print("%g W = %.2f dBm" % (WATTS[index], 10.0 * math.log10(WATTS[index] * 1000.0)))

for index in range(len(DBM)):
    print("%g dBm = %.4g W" % (DBM[index], (10.0 ** (DBM[index] / 10.0)) / 1000.0))
