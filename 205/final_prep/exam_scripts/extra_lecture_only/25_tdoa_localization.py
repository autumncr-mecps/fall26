# Time difference of arrival: anchor 1 is the reference.
#   d_i - d_1 = c * (t_i - t_1)   ->  solve the hyperbolas numerically (grid search).
import math
# ===================== INPUTS: change these =====================
ANCHORS = [(-1.0, 0.0), (4.0, 0.0), (1.0, 4.0)]
TIMES_US = [1.0, 1.01, 1.0104]
SEARCH_MIN = -10.0
SEARCH_MAX = 10.0
OPTIONS = []             # e.g. [(0, 0), (1, 1)]
# ================================================================

c = 3.0e8
differences = []
for index in range(1, len(ANCHORS)):
    delta = c * (TIMES_US[index] - TIMES_US[0]) * 1e-6
    differences.append(delta)
    print("d%d - d1 = %.3f m" % (index + 1, delta))


def total_error(px, py):
    d1 = math.sqrt((px - ANCHORS[0][0]) ** 2 + (py - ANCHORS[0][1]) ** 2)
    error = 0.0
    for index in range(1, len(ANCHORS)):
        di = math.sqrt((px - ANCHORS[index][0]) ** 2 + (py - ANCHORS[index][1]) ** 2)
        miss = (di - d1) - differences[index - 1]
        error = error + miss * miss
    return error


best_x = 0.0
best_y = 0.0
best_error = None
step = (SEARCH_MAX - SEARCH_MIN) / 400.0
for i in range(401):
    for j in range(401):
        px = SEARCH_MIN + i * step
        py = SEARCH_MIN + j * step
        error = total_error(px, py)
        if best_error is None or error < best_error:
            best_error = error
            best_x = px
            best_y = py
# refine around the best point
for round_number in range(4):
    step = step / 10.0
    center_x = best_x
    center_y = best_y
    for i in range(-20, 21):
        for j in range(-20, 21):
            px = center_x + i * step
            py = center_y + j * step
            error = total_error(px, py)
            if error < best_error:
                best_error = error
                best_x = px
                best_y = py
print("ANSWER x = %.2f, y = %.2f   (squared error %.2e)" % (best_x, best_y, best_error))

for index in range(len(OPTIONS)):
    px = OPTIONS[index][0]
    py = OPTIONS[index][1]
    print("option (%g, %g): squared error %.4f" % (px, py, total_error(px, py)))
