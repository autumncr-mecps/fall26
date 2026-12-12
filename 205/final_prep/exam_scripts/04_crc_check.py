# Is a received CRC / cyclic codeword valid? If not, correct it.
# Lecture method: divide the received word by the generator.
#   remainder 0  -> no error
#   otherwise    -> corrected word = received XOR remainder (lined up at the right end)
# ===================== INPUTS: change these =====================
RECEIVED = "10011100111"
DIVISOR = "1001"          # x^3 + 1  ->  1001   (one bit per power, highest first)
OPTIONS = ["10011100011", "10011100110", "10011100101"]   # leave [] if none
# ================================================================


def remainder_of(bits_text, divisor_text):
    working = []
    for index in range(len(bits_text)):
        working.append(int(bits_text[index]))
    for start in range(len(working) - len(divisor_text) + 1):
        if working[start] == 1:
            for offset in range(len(divisor_text)):
                working[start + offset] = working[start + offset] ^ int(divisor_text[offset])
    result = ""
    for index in range(len(working) - (len(divisor_text) - 1), len(working)):
        result = result + str(working[index])
    return result


remainder = remainder_of(RECEIVED, DIVISOR)
print("remainder of", RECEIVED, "=", remainder)
if "1" in remainder:
    padded = "0" * (len(RECEIVED) - len(remainder)) + remainder
    corrected = ""
    for index in range(len(RECEIVED)):
        corrected = corrected + str(int(RECEIVED[index]) ^ int(padded[index]))
    print("-> ERROR detected")
    print("ANSWER (lecture correction, received XOR remainder):", corrected)
    print("check: remainder of corrected =", remainder_of(corrected, DIVISOR))
else:
    print("ANSWER: valid codeword, no error")

print("")
for index in range(len(OPTIONS)):
    option = OPTIONS[index]
    option_remainder = remainder_of(option, DIVISOR)
    if "1" in option_remainder:
        status = "not valid"
    else:
        status = "VALID"
    print("option", option, "remainder", option_remainder, status)
