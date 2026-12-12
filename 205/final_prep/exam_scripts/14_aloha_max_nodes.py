# ALOHA: maximum number of sensors a channel can support.
import math
# ===================== INPUTS: change these =====================
CHANNEL_BPS = 128000.0
BITS_PER_NODE = 500.0
PERIOD_S = 5.0
# ================================================================

node_bps = BITS_PER_NODE / PERIOD_S
pure_max = 1.0 / (2.0 * math.e)
slotted_max = 1.0 / math.e
pure_nodes = int((CHANNEL_BPS * pure_max) // node_bps)
slotted_nodes = int((CHANNEL_BPS * slotted_max) // node_bps)

print("per node rate = %.2f bps" % node_bps)
print("pure    S_max = %.4f -> usable %.0f bps -> ANSWER %d nodes" % (pure_max, CHANNEL_BPS * pure_max, pure_nodes))
print("slotted S_max = %.4f -> usable %.0f bps -> ANSWER %d nodes" % (slotted_max, CHANNEL_BPS * slotted_max, slotted_nodes))
