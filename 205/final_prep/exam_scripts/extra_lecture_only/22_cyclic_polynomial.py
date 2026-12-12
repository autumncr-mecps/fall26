# Cyclic codes with polynomials (lecture convention: leftmost bit = highest power).
#   1011 -> x^3 + x + 1
# Part A: encode by multiplying message u(x) by generator g(x): c(x) = u(x) g(x)
# Part B: divide any word by g(x) and show quotient and remainder
# ===================== INPUTS: change these =====================
MESSAGE = "1011"         # u(x) = x^3 + x + 1
GENERATOR = "101"        # g(x) = x^2 + 1
DIVIDEND = "1101"        # Part B: x^3 + x^2 + 1
DIVISOR = "101"          # Part B: x^2 + 1
# ================================================================


def poly_text(bits):
    terms = []
    degree = len(bits) - 1
    for i in range(len(bits)):
        power = degree - i
        if bits[i] == "1":
            if power == 0:
                terms.append("1")
            elif power == 1:
                terms.append("x")
            else:
                terms.append("x^" + str(power))
    if len(terms) == 0:
        return "0"
    return " + ".join(terms)


# Part A: multiply (XOR of shifted copies)
product = [0] * (len(MESSAGE) + len(GENERATOR) - 1)
for i in range(len(MESSAGE)):
    if MESSAGE[i] == "1":
        for j in range(len(GENERATOR)):
            product[i + j] = product[i + j] ^ int(GENERATOR[j])
product_text = ""
for i in range(len(product)):
    product_text = product_text + str(product[i])
print("u(x) =", poly_text(MESSAGE))
print("g(x) =", poly_text(GENERATOR))
print("ANSWER codeword c(x) = u(x)g(x) =", poly_text(product_text), " ->", product_text)

# Part B: long division
working = []
for i in range(len(DIVIDEND)):
    working.append(int(DIVIDEND[i]))
quotient = ""
for start in range(len(working) - len(DIVISOR) + 1):
    if working[start] == 1:
        quotient = quotient + "1"
        for j in range(len(DIVISOR)):
            working[start + j] = working[start + j] ^ int(DIVISOR[j])
    else:
        quotient = quotient + "0"
remainder = ""
for i in range(len(working) - (len(DIVISOR) - 1), len(working)):
    remainder = remainder + str(working[i])
print("")
print("(%s) / (%s)" % (poly_text(DIVIDEND), poly_text(DIVISOR)))
print("ANSWER quotient  =", poly_text(quotient), " ->", quotient)
print("ANSWER remainder =", poly_text(remainder), " ->", remainder)
