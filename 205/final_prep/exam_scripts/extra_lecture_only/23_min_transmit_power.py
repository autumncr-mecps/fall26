# Minimum transmit power so outage stays below a target.
# Model: loss = A + B*log10(d) + X_sigma
#   Pt - A - B*log10(d) - sensitivity > Qinv(outage) * sigma
import math
# ===================== INPUTS: change these =====================
A = 40.0
B = 24.0
DISTANCE = 10.0
SENSITIVITY_DBM = -50.0
VARIANCE = 100.0         # from G(0, VARIANCE), e.g. 10^2
OUTAGE = 0.01
# ================================================================


def q_function(value):
    return 0.5 * math.erfc(value / math.sqrt(2.0))


low = -10.0
high = 10.0
for step in range(200):
    middle = (low + high) / 2.0
    if q_function(middle) > OUTAGE:
        low = middle
    else:
        high = middle
z = (low + high) / 2.0
sigma = math.sqrt(VARIANCE)
average_loss = A + B * math.log10(DISTANCE)
margin = z * sigma
min_power = average_loss + SENSITIVITY_DBM + margin
print("Qinv(%g) = %.3f   (lecture rounds 1%% -> 2.3, 5%% -> 1.65)" % (OUTAGE, z))
print("average loss = %.2f dB" % average_loss)
print("fade margin  = %.2f dB" % margin)
print("ANSWER Pt > %.2f dBm" % min_power)
