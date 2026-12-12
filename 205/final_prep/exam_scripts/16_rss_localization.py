# Received signal strength localization with N >= 3 anchors.
# loss = TX - RX = A + B*log10(d)  ->  d = 10^((loss - A)/B)
# then lecture least squares: [x y]^T = (A^T A)^-1 A^T b
import math
# ===================== INPUTS: change these =====================
ANCHORS = [(2.0, 2.0), (1.0, -1.0), (-3.0, 1.0)]
RX_DBM = [-7.5, -12.0, -21.0]
TX_DBM = 0.0
A = 3.0                  # constant in the loss model
B = 30.0                 # coefficient in front of log10(d)  (B = 10*n)
OPTIONS = [(2, 1), (1, 0), (1, 1), (-1, 0)]    # leave [] if none
# If the question (or lecture) rounds the distances, type them here instead,
# e.g. [10 ** 0.5, 10 ** 0.5, 2.0, 18 ** 0.5]. Leave None to compute them.
DISTANCES_OVERRIDE = None
# ================================================================

distances = []
for index in range(len(ANCHORS)):
    loss = TX_DBM - RX_DBM[index]
    d = 10.0 ** ((loss - A) / B)
    distances.append(d)
    print("anchor %d: loss %.2f dB -> d = %.3f  (d^2 = %.3f)" % (index + 1, loss, d, d * d))
if DISTANCES_OVERRIDE is not None:
    distances = DISTANCES_OVERRIDE
    print("using the distances typed in DISTANCES_OVERRIDE")

last = len(ANCHORS) - 1
xn = ANCHORS[last][0]
yn = ANCHORS[last][1]
dn = distances[last]
ata = [[0.0, 0.0], [0.0, 0.0]]
atb = [0.0, 0.0]
for index in range(last):
    xi = ANCHORS[index][0]
    yi = ANCHORS[index][1]
    di = distances[index]
    a1 = 2.0 * (xi - xn)
    a2 = 2.0 * (yi - yn)
    b = xi * xi + yi * yi - xn * xn - yn * yn + dn * dn - di * di
    print("row %d: %.3f x + %.3f y = %.3f" % (index + 1, a1, a2, b))
    ata[0][0] = ata[0][0] + a1 * a1
    ata[0][1] = ata[0][1] + a1 * a2
    ata[1][0] = ata[1][0] + a2 * a1
    ata[1][1] = ata[1][1] + a2 * a2
    atb[0] = atb[0] + a1 * b
    atb[1] = atb[1] + a2 * b
det = ata[0][0] * ata[1][1] - ata[0][1] * ata[1][0]
x = (atb[0] * ata[1][1] - ata[0][1] * atb[1]) / det
y = (ata[0][0] * atb[1] - ata[1][0] * atb[0]) / det
print("ANSWER x = %.2f, y = %.2f" % (x, y))

print("")
for index in range(len(OPTIONS)):
    px = OPTIONS[index][0]
    py = OPTIONS[index][1]
    error = 0.0
    for a_index in range(len(ANCHORS)):
        dx = px - ANCHORS[a_index][0]
        dy = py - ANCHORS[a_index][1]
        error = error + abs(math.sqrt(dx * dx + dy * dy) - distances[a_index])
    print("option (%g, %g): total distance error %.3f" % (px, py, error))
