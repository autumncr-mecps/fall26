# Decode QAM/QPSK/BPSK symbols and find the probability of a received bit pattern.
# Lecture 16QAM table: first 2 bits pick a (cos), last 2 bits pick b (sin)
#   00 -> -3,  01 -> -1,  11 -> +1,  10 -> +3
# Lecture bit error probability: p = Q( A / sqrt(2*N0) ), N0 = noise variance given
import math
# ===================== INPUTS: change these =====================
SYMBOLS = [(-1, 3), (-3, 1), (3, 1)]   # (a, b) per slot: a = cos number, b = sin number
SENT = "000"
RECEIVED = "010"
A = 1.0                  # amplitude (distance to the decision threshold)
NOISE_VARIANCE = 0.01    # from G(0, NOISE_VARIANCE)  -> N0
MAPPING = {-3: "00", -1: "01", 1: "11", 3: "10"}
# ================================================================

words = []
for index in range(len(SYMBOLS)):
    a = SYMBOLS[index][0]
    b = SYMBOLS[index][1]
    word = MAPPING[a] + MAPPING[b]
    words.append(word)
    print("slot %d: a=%d -> %s, b=%d -> %s  =>  %s" % (index + 1, a, MAPPING[a], b, MAPPING[b], word))
print("ANSWER stream:", ",".join(words))

argument = A / math.sqrt(2.0 * NOISE_VARIANCE)
p = 0.5 * math.erfc(argument / math.sqrt(2.0))
flips = 0
same = 0
for index in range(len(SENT)):
    if SENT[index] != RECEIVED[index]:
        flips = flips + 1
    else:
        same = same + 1
total = (p ** flips) * ((1.0 - p) ** same)
print("")
print("p = Q(A/sqrt(2*N0)) = Q(%.3f) = %.3e" % (argument, p))
print("ANSWER probability = Q(%.2f)^%d * (1 - Q(%.2f))^%d = %.3e" % (argument, flips, argument, same, total))
