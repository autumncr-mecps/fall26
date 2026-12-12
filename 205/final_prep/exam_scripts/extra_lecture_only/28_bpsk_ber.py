# BPSK decode and bit error probability (lecture).
#   s(t) = a_k cos(2 pi fc t), a_k = +1 -> bit 1, a_k = -1 -> bit 0
#   p = Q( A / sqrt(2*N0) ), N0 = noise variance given
import math
# ===================== INPUTS: change these =====================
SYMBOLS = [1, -1, -1, 1]     # a_k for each slot (number in front of cos)
RECEIVED = "1000"            # pattern whose probability you want
A = 1.0
NOISE_VARIANCE = 0.1
# ================================================================

sent = ""
for index in range(len(SYMBOLS)):
    if SYMBOLS[index] > 0:
        sent = sent + "1"
    else:
        sent = sent + "0"
print("ANSWER transmitted stream:", sent)

argument = A / math.sqrt(2.0 * NOISE_VARIANCE)
p = 0.5 * math.erfc(argument / math.sqrt(2.0))
flips = 0
same = 0
for index in range(len(sent)):
    if sent[index] != RECEIVED[index]:
        flips = flips + 1
    else:
        same = same + 1
total = (p ** flips) * ((1.0 - p) ** same)
print("p = Q(%.3f) = %.4f   (1/sqrt(0.2) = 2.236 in the lecture example)" % (argument, p))
print("ANSWER P(received %s) = Q(%.3f)^%d (1-Q(%.3f))^%d = %.4e" % (RECEIVED, argument, flips, argument, same, total))
print("       lecture writes just Q(%.3f) = %.4f when only the flipped bit is counted" % (argument, p))
