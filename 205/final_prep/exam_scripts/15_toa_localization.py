# Time of arrival localization with N >= 3 anchors.
# d_i = c * t_i, then lecture least squares: [x y]^T = (A^T A)^-1 A^T b
import math
# ===================== INPUTS: change these =====================
ANCHORS = [(0.0, 10.0), (0.0, 0.0), (20.0, 0.0)]
TIMES_NS = [37.26, 37.26, 37.26]
#OPTIONS = [(0, 5), (10, 0), (0, 0), (10, 5)]   # leave [] if none
#OPTIONS = []
# ================================================================

distances = []
for index in range(len(ANCHORS)):
    d = 3.0e8 * TIMES_NS[index] * 1e-9
    distances.append(d)
    print("d%d = c * t = %.3f m" % (index + 1, d))

# Rows use the last anchor N as reference (lecture form)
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
