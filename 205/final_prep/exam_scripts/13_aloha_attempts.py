# ALOHA: offered load, success probability, average attempts, throughput.
#   slotted: P(success) = e^-G     pure: P(success) = e^-2G
#   P(first success on attempt k) = (1 - P)^(k-1) * P      average attempts = 1/P
import math
# ===================== INPUTS: change these =====================
REQUESTS_PER_SECOND = 50.0
FRAME_TIME_S = 0.040
SLOTTED = True           # False for pure ALOHA
ATTEMPT_K = 3            # probability the first success is on attempt k
# ================================================================

G = REQUESTS_PER_SECOND * FRAME_TIME_S
if SLOTTED:
    exponent = G
    name = "slotted"
else:
    exponent = 2.0 * G
    name = "pure"
success = math.exp(-exponent)
attempts = 1.0 / success
throughput = G * success
first_success_k = ((1.0 - success) ** (ATTEMPT_K - 1)) * success

print("%s ALOHA" % name)
print("G            = %.3f" % G)
print("P(success)   = e^-%.3f = %.4f" % (exponent, success))
print("throughput S = G * P(success) = %.4f" % throughput)
print("P(first success on attempt %d) = %.4f" % (ATTEMPT_K, first_success_k))
print("ANSWER average attempts = e^%.3f = %.3f" % (exponent, attempts))
