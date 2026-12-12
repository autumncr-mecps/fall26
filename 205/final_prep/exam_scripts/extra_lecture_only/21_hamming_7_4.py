# Lecture (7,4) Hamming code: abcd -> abcd xyz
#   x = a^b^d     y = a^c^d     z = b^c^d
# Encode messages, or check received 7-bit words and fix a single bit error.
# ===================== INPUTS: change these =====================
ENCODE = ["1000", "0000", "1100", "1110", "0100"]   # 4-bit messages to encode
CHECK = ["0100101", "1001010"]                       # 7-bit words to check
# ================================================================


def check_bits(a, b, c, d):
    x = a ^ b ^ d
    y = a ^ c ^ d
    z = b ^ c ^ d
    return x, y, z


for index in range(len(ENCODE)):
    m = ENCODE[index]
    a = int(m[0])
    b = int(m[1])
    c = int(m[2])
    d = int(m[3])
    x, y, z = check_bits(a, b, c, d)
    print("encode %s -> %s%d%d%d" % (m, m, x, y, z))

# Which bit is wrong for each pattern of mismatched check bits (x, y, z)
LOCATION = {
    (1, 1, 0): "a", (1, 0, 1): "b", (0, 1, 1): "c", (1, 1, 1): "d",
    (1, 0, 0): "x", (0, 1, 0): "y", (0, 0, 1): "z",
}
NAMES = "abcdxyz"

print("")
for index in range(len(CHECK)):
    word = CHECK[index]
    a = int(word[0])
    b = int(word[1])
    c = int(word[2])
    d = int(word[3])
    x, y, z = check_bits(a, b, c, d)
    mismatch = (x ^ int(word[4]), y ^ int(word[5]), z ^ int(word[6]))
    print("check %s: recomputed xyz = %d%d%d, received xyz = %s, mismatch = %s"
          % (word, x, y, z, word[4:], mismatch))
    if mismatch == (0, 0, 0):
        print("  ANSWER: check bits consistent, no error")
    else:
        bad = LOCATION[mismatch]
        position = NAMES.index(bad)
        fixed = ""
        for i in range(7):
            if i == position:
                fixed = fixed + str(1 - int(word[i]))
            else:
                fixed = fixed + word[i]
        print("  ANSWER: bit %s is corrupted -> corrected word %s, message %s" % (bad, fixed, fixed[0:4]))
