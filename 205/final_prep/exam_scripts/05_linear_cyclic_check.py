# Is the code from G linear? cyclic?
# ===================== INPUTS: change these =====================
G = [
    "101",
    "011",
]
# ================================================================

num_rows = len(G)
length = len(G[0])
codewords = []
for message_number in range(2 ** num_rows):
    codeword = [0] * length
    for row in range(num_rows):
        bit = (message_number >> (num_rows - 1 - row)) & 1
        if bit == 1:
            for col in range(length):
                codeword[col] = codeword[col] ^ int(G[row][col])
    text = ""
    for col in range(length):
        text = text + str(codeword[col])
    codewords.append(text)
print("codewords:", codewords)

linear = True
for i in range(len(codewords)):
    for j in range(len(codewords)):
        xor_text = ""
        for col in range(length):
            xor_text = xor_text + str(int(codewords[i][col]) ^ int(codewords[j][col]))
        if xor_text not in codewords:
            linear = False

cyclic = linear
for i in range(len(codewords)):
    word = codewords[i]
    rotated = word[length - 1] + word[0:length - 1]
    print("  rotate", word, "->", rotated)
    if rotated not in codewords:
        cyclic = False

print("linear:", linear)
print("cyclic:", cyclic)
if linear and cyclic:
    print("ANSWER: both cyclic and linear")
elif linear:
    print("ANSWER: linear but not cyclic")
else:
    print("ANSWER: not linear (so not cyclic either)")
