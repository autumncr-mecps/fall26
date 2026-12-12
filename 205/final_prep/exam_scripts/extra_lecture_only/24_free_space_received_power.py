# Free-space path loss with antenna gains.
#   loss = (4*pi*d)^2 / (Gt * Gr * lambda^2)      lambda = c / f
import math
# ===================== INPUTS: change these =====================
TX_WATTS = 10.0
FREQUENCY_HZ = 900e6
GT = 2.0
GR = 1.0
DISTANCE = 5000.0
# ================================================================

wavelength = 3.0e8 / FREQUENCY_HZ
loss_linear = ((4.0 * math.pi * DISTANCE) ** 2) / (GT * GR * wavelength ** 2)
loss_db = 10.0 * math.log10(loss_linear)
tx_dbw = 10.0 * math.log10(TX_WATTS)
rx_dbw = tx_dbw - loss_db
print("lambda = %.4f m" % wavelength)
print("loss   = %.2f dB" % loss_db)
print("Pt     = %.2f dBW = %.2f dBm" % (tx_dbw, tx_dbw + 30.0))
print("ANSWER Pr = %.2f dBW = %.2f dBm" % (rx_dbw, rx_dbw + 30.0))
