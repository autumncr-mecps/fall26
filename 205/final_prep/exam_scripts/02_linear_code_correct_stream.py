# Which received words are invalid, and what do they correct to?
# ===================== INPUTS: change these =====================
G = [
    "00111",
    "11001",
]
RECEIVED = ["11001", "11001", "00001", "11111", "00000", "00111"]
# ================================================================

num_rows = len(G)
length = len(G[0])
dictionary = []
print("Valid codewords:")
for message_number in range(2 ** num_rows):
    codeword = [0] * length
    message_text = ""
    for row in range(num_rows):
        bit = (message_number >> (num_rows - 1 - row)) & 1
        message_text = message_text + str(bit)
        if bit == 1:
            for col in range(length):
                codeword[col] = codeword[col] ^ int(G[row][col])
    codeword_text = ""
    for col in range(length):
        codeword_text = codeword_text + str(codeword[col])
    dictionary.append(codeword_text)
    print("  message", message_text, "->", codeword_text)

print("")
for index in range(len(RECEIVED)):
    word = RECEIVED[index]
    best = None
    best_distance = None
    distance_notes = ""
    for code_index in range(len(dictionary)):
        codeword = dictionary[code_index]
        distance = 0
        for col in range(length):
            if word[col] != codeword[col]:
                distance = distance + 1
        distance_notes = distance_notes + "  " + codeword + ":" + str(distance)
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best = codeword
    if best_distance == 0:
        print(word, "VALID")
    else:
        print(word, "INVALID ->", best, "   distances:" + distance_notes)
