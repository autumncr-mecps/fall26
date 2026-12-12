# Co-channel interference with hexagonal cells (6 first-tier interferers).
#   S/I = (1/6) * (3N)^(n/2)        N = cluster size = i^2 + i*j + j^2
# Part A: given N, which path loss exponent n meets the S/I target?
# Part B: given n, what is the smallest valid cluster size N?
import math
# ===================== INPUTS: change these =====================
TARGET_SIR_DB = 7.0
CLUSTER_SIZE = 3                 # Part A: number of free channels = N
N_OPTIONS = [4, 3, 2.5, 2]       # Part A: path loss exponents to test
PATHLOSS_N = 4                   # Part B: path loss exponent
INTERFERERS = 6
# ================================================================

target_linear = 10.0 ** (TARGET_SIR_DB / 10.0)
print("target S/I = %.2f dB = %.3f (linear)" % (TARGET_SIR_DB, target_linear))

print("")
print("Part A: N =", CLUSTER_SIZE)
for index in range(len(N_OPTIONS)):
    n = N_OPTIONS[index]
    sir_linear = ((3.0 * CLUSTER_SIZE) ** (n / 2.0)) / INTERFERERS
    sir_db = 10.0 * math.log10(sir_linear)
    if sir_db >= TARGET_SIR_DB:
        status = "meets target"
    else:
        status = "too low"
    print("  n = %-4g S/I = %6.2f dB  %s" % (n, sir_db, status))
min_n = math.log(target_linear * INTERFERERS) / math.log(math.sqrt(3.0 * CLUSTER_SIZE))
print("  minimum n needed = %.3f" % min_n)

print("")
print("Part B: n =", PATHLOSS_N)
min_cluster = ((target_linear * INTERFERERS) ** (2.0 / PATHLOSS_N)) / 3.0
print("  need N > %.3f" % min_cluster)
valid_sizes = []
for i in range(0, 8):
    for j in range(0, 8):
        size = i * i + i * j + j * j
        if size > 0 and size not in valid_sizes:
            valid_sizes.append(size)
valid_sizes.sort()
print("  valid cluster sizes:", valid_sizes[0:12])
for index in range(len(valid_sizes)):
    if valid_sizes[index] >= min_cluster:
        print("ANSWER smallest cluster size N =", valid_sizes[index])
        break
