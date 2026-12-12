# Probability of outage at a given distance (one- or two-slope model).
import math
from scipy import special as sp

# ===================== INPUTS: change these =====================
TX_POWER = 10.0          # value
TX_UNIT = "W"            # "W", "mW", or "dBm"
FREQUENCY_HZ = 2.4e9     # used for free-space l(d0)
L_D0_GIVEN = None        # set a number (dB) if the question gives l(d0); None = free space
D0 = 5.0                # meters
DB = 800.0              # breakpoint in meters; set None for a single-slope model
N1 = 2.1
N2 = 3.7                 # ignored if DB is None
DISTANCE = 3500.0        # meters
THRESHOLD_DBM = -92.0    # outage threshold / sensitivity
VARIANCE = 16.0          # from G(0, VARIANCE); sigma = sqrt
# ================================================================

if TX_UNIT == "W":
    tx_dbm = 10.0 * math.log10(TX_POWER * 1000.0)
elif TX_UNIT == "mW":
    tx_dbm = 10.0 * math.log10(TX_POWER)
else:
    tx_dbm = TX_POWER

if L_D0_GIVEN is None:
    wavelength = 3.0e8 / FREQUENCY_HZ
    l_d0 = 20.0 * math.log10(4.0 * math.pi * D0 / wavelength)
    print("wavelength =", round(wavelength, 4), "m")
else:
    l_d0 = L_D0_GIVEN

if DB is None or DISTANCE <= DB:
    term1 = 10.0 * N1 * math.log10(DISTANCE / D0)
    term2 = 0.0
else:
    term1 = 10.0 * N1 * math.log10(DB / D0)
    term2 = 10.0 * N2 * math.log10(DISTANCE / DB)
average_loss = l_d0 + term1 + term2

average_rx = tx_dbm - average_loss
margin = average_rx - THRESHOLD_DBM
sigma = math.sqrt(VARIANCE)
z = margin / sigma
def qfunc(x):
    return 0.5-0.5*sp.erf(x/math.sqrt(2))
outage = qfunc(z)

print("Pt        = %.2f dBm" % tx_dbm)
print("l(d0)     = %.2f dB" % l_d0)
print("n1 term   = %.2f dB" % term1)
print("n2 term   = %.2f dB" % term2)
print("avg loss  = %.2f dB" % average_loss)
print("avg Pr    = %.2f dBm" % average_rx)
print("margin    = %.2f dB" % margin)
print("sigma     = %.2f dB" % sigma)
print("z         = %.3f" % z)
print("ANSWER P(outage) = Q(%.3f) = %f = %f percent" % (z, outage, outage * 100.0))
