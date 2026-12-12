# ============================================================
#  CDMA Decoder — General N-length / N-user
#  Formula: d_i = (s · c_i) / N
# ============================================================

def dot_product(a, b):
    return sum(x * y for x, y in zip(a, b))

def decode_cdma(received_signal, codes):
    N = len(received_signal)
    print("=" * 50)
    print(f"  CDMA DECODER  |  Code length N = {N}  |  Users = {len(codes)}")
    print("=" * 50)
    print(f"  Received signal s = {received_signal}\n")

    results = []
    for i, (name, code) in enumerate(codes.items()):
        dp = dot_product(received_signal, code)
        d  = dp / N

        # Interpret result
        if   d ==  1: meaning = "Sent  +1 (bit 1)"
        elif d == -1: meaning = "Sent  -1 (bit 0)"
        elif d ==  0: meaning = "Send   0 (Silent; did not transmit)"
        else:         meaning = f"Value = {d}"

        print(f"  Node {i+1} ({name}):")
        print(f"    Code      : {code}")
        print(f"    Dot product s · c = {dp}")
        print(f"    d = {dp} / {N} = {d}  →  {meaning}")
        print()
        results.append((name, d, meaning))

    print("=" * 50)
    print("  SUMMARY")
    print("=" * 50)
    for name, d, meaning in results:
        print(f"  {name}: {meaning}")
    print("=" * 50)
    return results


# ── PROBLEM INPUT ────────────────────────────────────────────
# Swap in any received signal and codes below

RECIEVED = [0, -2, 4, -2, 0, -2, -4, -2]

CODES = {
    "c1": [ 1,  1,  1,  1,  1,  1,  1,  1],
    "c2": [ 1, -1,  1, -1,  1, -1,  1, -1],
    "c3": [ 1,  1, -1, -1,  1,  1, -1, -1],
    "c4": [ 1, -1, -1,  1,  1, -1, -1,  1],
    "c5": [ 1,  1,  1,  1, -1, -1, -1, -1],
    "c6": [ 1, -1,  1, -1, -1,  1, -1,  1],
    "c7": [ 1,  1, -1, -1, -1, -1,  1,  1],
    "c8": [ 1, -1, -1,  1, -1,  1,  1, -1],
}

# ── RUN ──────────────────────────────────────────────────────
decode_cdma(RECIEVED, CODES)