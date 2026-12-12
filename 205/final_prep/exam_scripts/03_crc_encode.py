# Build a CRC codeword.
# ===================== INPUTS: change these =====================
MESSAGE = "11001001"
DIVISOR = "1001"        # x^3 + 1  ->  1001   (one bit per power, highest first)
# ================================================================

num_check = len(DIVISOR) - 1
working = []
for index in range(len(MESSAGE)):
    working.append(int(MESSAGE[index]))
for index in range(num_check):
    working.append(0)

for start in range(len(working) - len(DIVISOR) + 1):
    if working[start] == 1:
        for offset in range(len(DIVISOR)):
            working[start + offset] = working[start + offset] ^ int(DIVISOR[offset])

remainder = ""
for index in range(len(working) - num_check, len(working)):
    remainder = remainder + str(working[index])

print("dividend  =", MESSAGE + "0" * num_check)
print("remainder =", remainder)
print("ANSWER codeword =", MESSAGE + remainder)
