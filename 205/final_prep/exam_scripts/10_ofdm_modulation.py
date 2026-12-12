# OFDM / FDM: which modulation is needed, or what data rate do you get?
#   data rate = data subcarriers * bits per symbol * coding rate / symbol time
# ===================== INPUTS: change these =====================
SUBCARRIERS = 64          # subcarriers that carry data (WiFi: 48 of 64)
SYMBOL_TIME_S = 4e-6
CODING_RATE = 1.0         # 1 if no channel coding; WiFi uses 1/2, 2/3, 3/4
DATA_RATE_BPS = 80e6      # Part A: required data rate
MODULATION_FOR_RATE = "64QAM"   # Part B: compute the data rate for this modulation
# ================================================================

MODULATIONS = [("BPSK", 1), ("QPSK", 2), ("16QAM", 4), ("64QAM", 6), ("256QAM", 8)]

symbols_per_second = SUBCARRIERS / SYMBOL_TIME_S
print("total symbol rate = %d / %g s = %.0f symbols/s" % (SUBCARRIERS, SYMBOL_TIME_S, symbols_per_second))

needed_bits = DATA_RATE_BPS / (symbols_per_second * CODING_RATE)
print("Part A: bits per symbol needed = %.3f  (round UP)" % needed_bits)
for index in range(len(MODULATIONS)):
    name = MODULATIONS[index][0]
    bits = MODULATIONS[index][1]
    if bits >= needed_bits:
        print("ANSWER modulation:", name, "(", bits, "bits/symbol )")
        break

for index in range(len(MODULATIONS)):
    if MODULATIONS[index][0] == MODULATION_FOR_RATE:
        bits = MODULATIONS[index][1]
        rate = symbols_per_second * bits * CODING_RATE
        print("Part B: %s gives %.3f Mbit/s" % (MODULATION_FOR_RATE, rate / 1e6))
