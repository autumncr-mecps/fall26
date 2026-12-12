# Fingerprinting: which anchor is closest to the target?
# ===================== INPUTS: change these =====================
# One row per reference, one column per anchor (copy the matrix as shown)
S = [
    [-23.5, -21.7, -20.5, -21.7, -19.0, -16.5, -20.5, -16.5, -9.5],
    [-19.0, -21.7, -24.0, -21.7, -23.5, -25.0, -24.0, -25.0, -26.5],
    [-20.5, -16.4, -9.5, -20.5, -16.5, -9.5, -21.7, -19.0, -16.5],
]
TARGET = [-22.5, -23.0, -14.5]
# ================================================================

best = 0
scores = []
for anchor in range(len(S[0])):
    total = 0.0
    for reference in range(len(S)):
        difference = S[reference][anchor] - TARGET[reference]
        total = total + difference * difference
    scores.append(total)
    print("A%d: D = %.2f" % (anchor + 1, total))
    if total < scores[best]:
        best = anchor
print("ANSWER: anchor A%d" % (best + 1))
