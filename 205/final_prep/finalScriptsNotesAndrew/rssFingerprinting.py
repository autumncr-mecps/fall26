################################################################################
# Question 5 — RSS Fingerprinting Localisation
#
# INPUTS (edit this section only):
#   S_matrix   — 2-D list; row i = reference i, col j = anchor j
#                S[i][j] = RSS (dB) from reference i received at anchor j
#   anchor_nodes — list of (label, x, y) for every anchor
#   target_vec — 1-D list; one RSS value per reference, measured at target
#   K          — number of nearest neighbours to use (1 = nearest only)
################################################################################

import math

# ── INPUTS ────────────────────────────────────────────────────────────────────

# Fingerprint matrix  (3 references  ×  9 anchors)
# S[i][j]  =  RSS from reference i  to  anchor j   (dB)
S_matrix = [
    [-23.5, -21.7, -20.5, -21.7, -19.0, -16.5, -20.5, -16.5,  -9.5],  # Ref 1
    [-19.0, -21.7, -24.0, -21.7, -23.5, -25.0, -24.0, -25.0, -26.5],  # Ref 2
    [-20.5, -16.4,  -9.5, -20.5, -16.5,  -9.5, -21.7, -19.0, -16.5],  # Ref 3
]

# Anchor node positions  (label, x, y)
ANCHOR_NODES = [
    ("A1", 1,  1),
    ("A2", 0,  1),
    ("A3", -1, 1),
    ("A4", 1,  0),
    ("A5", 0,  0),
    ("A6", -1, 0),
    ("A7", 1, -1),
    ("A8", 0, -1),
    ("A9", -1,-1),
]

# RSS vector measured at the target node (one value per reference)
TARGET_VEC = [-22.5, -23.0, -14.5]

# k for k-NN  (k=1 → nearest neighbour only)
K = 1

# ── MODULE 1: build fingerprint database ──────────────────────────────────────

def build_fingerprint_db(S, anchors):
    """
    Transpose S so each anchor gets its own fingerprint vector.

    Parameters
    ----------
    S       : list[list[float]]  shape (n_refs × n_anchors)
    anchors : list of (label, x, y)

    Returns
    -------
    db : list of dicts with keys 'label', 'x', 'y', 'fingerprint'
    """
    n_refs    = len(S)
    n_anchors = len(anchors)
    db = []
    for j in range(n_anchors):
        label, x, y = anchors[j]
        fp = [S[i][j] for i in range(n_refs)]
        db.append({"label": label, "x": x, "y": y, "fingerprint": fp})
    return db

# ── MODULE 2: distance metric ─────────────────────────────────────────────────

def euclidean(v1, v2):
    """Euclidean distance between two equal-length RSS vectors."""
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(v1, v2)))

def manhattan(v1, v2):
    """Manhattan distance — optional alternative metric."""
    return sum(abs(a - b) for a, b in zip(v1, v2))

# ── MODULE 3: score every anchor ──────────────────────────────────────────────

def score_anchors(db, target, metric=euclidean):
    """
    Compute distance from target RSS vector to every anchor's fingerprint.

    Returns list of dicts sorted by distance (ascending).
    """
    results = []
    for entry in db:
        d = metric(target, entry["fingerprint"])
        results.append({**entry, "dist": d})
    return sorted(results, key=lambda r: r["dist"])

# ── MODULE 4: k-NN weighted position estimate ─────────────────────────────────

def knn_estimate(ranked, k=1):
    """
    Weighted average position of the k closest anchors.
    Weight = 1 / distance  (inverse-distance weighting).
    k=1 simply returns the nearest anchor position.
    """
    top_k = ranked[:k]
    if k == 1:
        a = top_k[0]
        return (a["x"], a["y"]), a["label"]
    weights = [1.0 / r["dist"] if r["dist"] > 0 else 1e9 for r in top_k]
    total_w = sum(weights)
    est_x = sum(w * r["x"] for w, r in zip(weights, top_k)) / total_w
    est_y = sum(w * r["y"] for w, r in zip(weights, top_k)) / total_w
    labels = ", ".join(r["label"] for r in top_k)
    return (round(est_x, 4), round(est_y, 4)), labels

# ── MODULE 5: main solver + report ────────────────────────────────────────────

def fingerprint_solve(S, anchors, target, k=1, metric=euclidean):
    """
    Full fingerprinting pipeline.

    Parameters
    ----------
    S       : fingerprint matrix (n_refs × n_anchors)
    anchors : list of (label, x, y)
    target  : list of RSS values at target (one per reference)
    k       : number of nearest neighbours
    metric  : distance function (euclidean or manhattan)
    """
    n_refs = len(S)
    print("\n========== FINGERPRINTING SOLVER ==========")
    print(f"References  : {n_refs}")
    print(f"Anchors     : {len(anchors)}")
    print(f"Target RSS  : {target}  dB")
    print(f"k (k-NN)    : {k}")
    print(f"Metric      : {metric.__name__}")
    print("-------------------------------------------")

    db     = build_fingerprint_db(S, anchors)
    ranked = score_anchors(db, target, metric)

    print(f"\n{'Anchor':8} {'Pos':<12} {'Fingerprint':<35} {'Distance':>10}")
    print("-" * 70)
    for r in ranked:
        pos = f"({r['x']}, {r['y']})"
        fp  = f"{r['fingerprint']}"
        print(f"{r['label']:8} {pos:<12} {fp:<35} {r['dist']:>10.4f}")

    est_pos, used = knn_estimate(ranked, k)
    print("\n========== RESULT =========================")
    print(f"Nearest anchor(s) : {used}")
    print(f"Estimated position: {est_pos}")
    print("===========================================")
    return est_pos

# ── ENTRY POINT ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    fingerprint_solve(S_matrix, ANCHOR_NODES, TARGET_VEC, k=K)