# Clock drift delta from the offset measured after some elapsed time.
# ===================== INPUTS: change these =====================
T1 = 0.0
T2 = 25.0
T3 = 35.0
T4 = 40.0
TIMESTAMP_UNIT_S = 0.001   # timestamps above are in ms
ELAPSED_S = 3600.0         # 1 hour
# ================================================================

forward = T2 - T1
back = T4 - T3
offset = (forward - back) / 2.0
offset_s = offset * TIMESTAMP_UNIT_S
delta = offset_s / ELAPSED_S
print("offset = %g (timestamp units) = %g s" % (offset, offset_s))
print("ANSWER delta = %.3e  (%.2f ppm)" % (delta, delta * 1e6))
