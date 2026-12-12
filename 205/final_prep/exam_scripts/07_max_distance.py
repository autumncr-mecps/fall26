# How far can the node be for a required connection probability?
# Model: loss(d) = A + B*log10(d) + X_sigma
import math
# ===================== INPUTS: change these =====================
TX_DBM = 5.0
A = 25.0                 # constant in the loss model
B = 30.0                 # coefficient in front of log10(d)  (B = 10*n)
SENSITIVITY_DBM = -50.0
VARIANCE = 16.0          # from G(0, VARIANCE)
CONNECT_PROBABILITY = 0.95
# ================================================================


def q_function(x):
    return 0.5 * math.erfc(x / math.sqrt(2.0))


outage = 1.0 - CONNECT_PROBABILITY
low = -10.0
high = 10.0
for step in range(200):
    middle = (low + high) / 2.0
    if q_function(middle) > outage:
        low = middle
    else:
        high = middle
z = (low + high) / 2.0

sigma = math.sqrt(VARIANCE)
margin = z * sigma
allowed_loss = TX_DBM - SENSITIVITY_DBM - margin
log_d = (allowed_loss - A) / B
distance = 10.0 ** log_d

print("outage target = %.4f" % outage)
print("z             = %.3f" % z)
print("sigma         = %.2f" % sigma)
print("fade margin   = %.2f dB" % margin)
print("allowed loss  = %.2f dB" % allowed_loss)
print("log10(d)      = %.4f" % log_d)
print("ANSWER d = %.2f" % distance)
