# FDMA / TDMA capacity: channels = total bandwidth / channel bandwidth,
# users = channels * time slots per frame.
# ===================== INPUTS: change these =====================
TOTAL_BANDWIDTH_HZ = 25e6
CHANNEL_BANDWIDTH_HZ = 200e3
SLOTS_PER_FRAME = 8
# ================================================================

channels = TOTAL_BANDWIDTH_HZ / CHANNEL_BANDWIDTH_HZ
users = channels * SLOTS_PER_FRAME
print("channels = %g / %g = %g" % (TOTAL_BANDWIDTH_HZ, CHANNEL_BANDWIDTH_HZ, channels))
print("ANSWER users = %g * %d = %g" % (channels, SLOTS_PER_FRAME, users))
