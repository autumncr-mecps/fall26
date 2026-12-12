# CDMA: recover each node's bits from the received sum.
# d_i = (1/L) * sum( received chip * code chip ), done once per bit period.
# ===================== INPUTS: change these =====================
CODES = [
    [1, 1, 1, 1, 1, 1, 1, 1],
    [1, -1, 1, -1, 1, -1, 1, -1],
    [1, 1, -1, -1, 1, 1, -1, -1],
    [1, -1, -1, 1, 1, -1, -1, 1],
    [1, 1, 1, 1, -1, -1, -1, -1],
    [1, -1, 1, -1, -1, 1, -1, 1],
    [1, 1, -1, -1, -1, -1, 1, 1],
    [1, -1, -1, 1, -1, 1, 1, -1],
]
# Paste the whole received sequence; if it is longer than one code, it is split
# into bit periods automatically.
RECEIVED = [0, -2, 4, -2, 0, -2, -4, -2]
# ================================================================

code_length = len(CODES[0])
num_periods = len(RECEIVED) // code_length
for node in range(len(CODES)):
    code = CODES[node]
    bits = []
    for period in range(num_periods):
        dot = 0
        for chip in range(code_length):
            dot = dot + RECEIVED[period * code_length + chip] * code[chip]
        value = dot / code_length
        bits.append("%g" % value)
    print("ANSWER d%d = %s" % (node + 1, ", ".join(bits)))
print("(0 means the node sent nothing)")
