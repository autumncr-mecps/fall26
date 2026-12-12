# Distance vector hop (range-free localization).
#   average hop size of anchor i = sum of distances to other anchors / sum of hops to them
#   distance from anchor i to target = hops * average hop size
import math
# ===================== INPUTS: change these =====================
ANCHOR = "RN1"
# For each OTHER anchor: (true distance from ANCHOR, number of hops from ANCHOR)
OTHER_ANCHORS = [(40.0, 2), (100.0, 6)]
HOPS_TO_TARGET = 3
# ================================================================

total_distance = 0.0
total_hops = 0
for index in range(len(OTHER_ANCHORS)):
    total_distance = total_distance + OTHER_ANCHORS[index][0]
    total_hops = total_hops + OTHER_ANCHORS[index][1]
hop_size = total_distance / total_hops
print("hop size of %s = %g / %d = %.3f" % (ANCHOR, total_distance, total_hops, hop_size))
print("ANSWER distance %s -> target = %d * %.3f = %.3f" % (ANCHOR, HOPS_TO_TARGET, hop_size, HOPS_TO_TARGET * hop_size))
# Distances between anchors from coordinates: sqrt((x1-x2)^2 + (y1-y2)^2)
