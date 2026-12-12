# How many error bits can a linear code detect and correct?
# ===================== INPUTS: change these =====================
G = [
    "1011100",
    "0101110",
    "0010111",
]
# ================================================================

num_rows = len(G)
length = len(G[0])
d_min = None
print("message -> codeword (weight)")
for message_number in range(2 ** num_rows):
    codeword = [0] * length
    message_text = ""
    for row in range(num_rows):
        bit = (message_number >> (num_rows - 1 - row)) & 1
        message_text = message_text + str(bit)
        if bit == 1:
            for col in range(length):
                codeword[col] = codeword[col] ^ int(G[row][col])
    weight = 0
    codeword_text = ""
    for col in range(length):
        weight = weight + codeword[col]
        codeword_text = codeword_text + str(codeword[col])
    print("  ", message_text, "->", codeword_text, "(", weight, ")")
    if weight > 0:
        if d_min is None:
            d_min = weight
        elif weight < d_min:
            d_min = weight

detect = d_min - 1
correct = (d_min - 1) // 2
print("")
print("d_min   =", d_min)
print("detect  =", detect, "  (d_min - 1)")
print("correct =", correct, "  floor((d_min - 1) / 2)")
print("ANSWER:", str(detect) + "," + str(correct))
