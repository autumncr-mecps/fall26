# Two-way message exchange: clock offset and delay.
# Enter only the part of the timestamps that differs (e.g. the msec field).
# ===================== INPUTS: change these =====================
T1 = 0.0     # A sends      (A's clock)
T2 = 20.0    # B receives   (B's clock)
T3 = 30.0    # B replies    (B's clock)
T4 = 38.0    # A receives   (A's clock)
# ================================================================

forward = T2 - T1
back = T4 - T3
offset = (forward - back) / 2.0
delay = (forward + back) / 2.0
print("forward = %g, return = %g" % (forward, back))
print("delay   = %g   (trap option)" % delay)
print("ANSWER offset = %g" % offset)
