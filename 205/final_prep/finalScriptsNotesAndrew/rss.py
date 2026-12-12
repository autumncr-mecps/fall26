# ═══════════════════════════════════════════════════════════════════
#  RSS-Based Localization Solver
#  Inputs : (beacon_x, beacon_y, received_power) per beacon
#           transmitted_power  (global or per-beacon override)
#           path_loss_model    (log-distance | free-space | custom)
#  Power units accepted : "dBm" | "dBW" | "mW" | "W"
#  Works for n ≥ 3 beacons; λ-tolerance snaps near-equal distances
# ═══════════════════════════════════════════════════════════════════
import numpy as np
from scipy.optimize import least_squares

# ══════════════════════════════════════════════════════════════════
#  USER INPUTS  ← edit here
# ══════════════════════════════════════════════════════════════════

# Each beacon dict: required keys  x, y, pr
#   optional overrides per beacon:
#     "pr_unit" : power unit for this beacon's received power
#     "pt"      : override transmitted power for this beacon
#     "pt_unit" : unit for the per-beacon pt override
BEACONS = [
    {"x":  2, "y":  2, "pr": -7.5},
    {"x":  1, "y": -1, "pr": -12.0},
    {"x": -3, "y":  1, "pr": -21.0},
]

PT         = 0.0     # global transmitted power value
POWER_UNIT = "dBm"  # global unit: "dBm" | "dBW" | "mW" | "W"

# Path-loss model — pick ONE type and fill its keys:
#
#   "log"        loss = A + B * log10(d)
#                keys: A (intercept), B (slope)
#
#   "free_space" standard Friis FSPL in dB
#                keys: freq_MHz (carrier frequency)
#
#   "custom"     bring your own functions
#                keys: loss_fn  callable(d)    → loss in dB
#                      dist_fn  callable(loss) → distance in metres
PATH_LOSS_MODEL = {
    "type": "log",
    "A": 3,
    "B": 30,
    # ── free-space example ──────────────────────────
    # "type": "free_space",  "freq_MHz": 2400,
    # ── custom example ──────────────────────────────
    # "type": "custom",
    #   "loss_fn": lambda d:    3 + 30*np.log10(d),
    #   "dist_fn": lambda L: 10**((L - 3) / 30),
}

LAMBDA = 0.001   # metres — distances within λ are treated as equal


# ══════════════════════════════════════════════════════════════════
#  MODULE 1 — Power unit normalisation  →  dBm
# ══════════════════════════════════════════════════════════════════
_DBM = {"dbm"}
_DBW = {"dbw", "db"}
_MW  = {"mw", "milliwatt", "milliwatts"}
_W   = {"w", "watt", "watts", "linear"}

def to_dBm(value, unit):
    """Convert any power unit to dBm."""
    u = unit.strip().lower()
    if u in _DBM: return value
    if u in _DBW: return value + 30
    if u in _MW:  return 10 * np.log10(value)
    if u in _W:   return 10 * np.log10(value * 1e3)
    raise ValueError(f"Unknown power unit '{unit}'. Use: dBm | dBW | mW | W")


# ══════════════════════════════════════════════════════════════════
#  MODULE 2 — Build distance-from-loss function
# ══════════════════════════════════════════════════════════════════
def build_dist_fn(model):
    """Return a callable  dist_fn(loss_dB) → metres  from a model dict."""
    t = model["type"].lower().strip()

    if t == "log":
        A, B = model["A"], model["B"]
        # loss = A + B·log10(d)  →  d = 10^((loss - A) / B)
        return lambda L: 10 ** ((L - A) / B)

    elif t == "free_space":
        f = model["freq_MHz"] * 1e6
        c = 3e8
        K = 20 * np.log10(4 * np.pi * f / c)   # FSPL constant (dB)
        # FSPL = 20·log10(d) + K  →  d = 10^((loss - K) / 20)
        return lambda L: 10 ** ((L - K) / 20)

    elif t == "custom":
        return model["dist_fn"]

    else:
        raise ValueError(f"Unknown model type '{t}'. Use: log | free_space | custom")


# ══════════════════════════════════════════════════════════════════
#  MODULE 3 — Parse beacons  →  list of {x, y, d, ...}
# ══════════════════════════════════════════════════════════════════
def parse_beacons(beacons, pt_global, unit_global, dist_fn):
    """
    Convert each beacon's received power to an estimated distance.
    Per-beacon keys  "pr_unit", "pt", "pt_unit"  override globals.
    """
    pt_dBm_global = to_dBm(pt_global, unit_global)
    parsed = []
    for i, b in enumerate(beacons):
        pr_unit  = b.get("pr_unit", unit_global)
        pr_dBm   = to_dBm(b["pr"], pr_unit)
        pt_dBm   = to_dBm(b["pt"], b.get("pt_unit", unit_global)) \
                   if "pt" in b else pt_dBm_global
        loss_dB  = pt_dBm - pr_dBm        # path loss = PT - PR  (both dBm)
        d        = dist_fn(loss_dB)
        parsed.append({
            "id": i + 1, "x": b["x"], "y": b["y"],
            "pr_dBm": pr_dBm, "pt_dBm": pt_dBm,
            "loss_dB": loss_dB, "d": d,
        })
    return parsed


# ══════════════════════════════════════════════════════════════════
#  MODULE 4 — λ-tolerance: snap near-equal distances
# ══════════════════════════════════════════════════════════════════
def apply_lambda(parsed, lam):
    """Snap any pair of distances within λ metres to their average."""
    for i in range(len(parsed)):
        for j in range(i + 1, len(parsed)):
            if abs(parsed[i]["d"] - parsed[j]["d"]) < lam:
                avg = (parsed[i]["d"] + parsed[j]["d"]) / 2
                print(f"  [λ-snap] Beacon {parsed[i]['id']} & {parsed[j]['id']}: "
                      f"{parsed[i]['d']:.4f} ≈ {parsed[j]['d']:.4f} m → snapped to {avg:.4f} m")
                parsed[i]["d"] = parsed[j]["d"] = avg
    return parsed


# ══════════════════════════════════════════════════════════════════
#  MODULE 5 — Circumcenter (equidistant special case)
# ══════════════════════════════════════════════════════════════════
def circumcenter(beacons):
    """Return circumcenter of first 3 beacons, or None if collinear."""
    (x1,y1),(x2,y2),(x3,y3) = [(b["x"],b["y"]) for b in beacons[:3]]
    ax, ay = x2-x1, y2-y1
    bx, by = x3-x1, y3-y1
    D = 2 * (ax*by - ay*bx)
    if abs(D) < 1e-10: return None   # collinear
    ux = (by*(ax**2+ay**2) - ay*(bx**2+by**2)) / D
    uy = (ax*(bx**2+by**2) - bx*(ax**2+ay**2)) / D
    return (x1+ux, y1+uy)


# ══════════════════════════════════════════════════════════════════
#  MODULE 6 — Multilateration residuals  (for scipy least_squares)
# ══════════════════════════════════════════════════════════════════
def rss_residuals(pos, beacons):
    """
    Range-difference residuals relative to beacon 0.
    Each equation:  (‖p − rᵢ‖ − dᵢ) − (‖p − r₀‖ − d₀) = 0
    Eliminates unknown clock offset; works for n ≥ 3.
    """
    x, y = pos
    d0 = beacons[0]["d"]
    r0 = np.array([beacons[0]["x"], beacons[0]["y"]])
    res = []
    for b in beacons[1:]:
        ri   = np.array([b["x"], b["y"]])
        calc = (np.linalg.norm([x,y] - ri) - b["d"]) \
             - (np.linalg.norm([x,y] - r0) - d0)
        res.append(calc)
    return res


# ══════════════════════════════════════════════════════════════════
#  MAIN SOLVER
# ══════════════════════════════════════════════════════════════════
def rss_solve(beacons=BEACONS, pt=PT, power_unit=POWER_UNIT,
              path_loss_model=PATH_LOSS_MODEL, lam=LAMBDA):

    print("═"*58)
    print("  RSS Localization Solver")
    print("═"*58)

    dist_fn = build_dist_fn(path_loss_model)
    parsed  = parse_beacons(beacons, pt, power_unit, dist_fn)

    print(f"\n  Power unit  : {power_unit}")
    print(f"  PT (global) : {to_dBm(pt, power_unit):.2f} dBm")
    print(f"  Path loss   : {path_loss_model}")
    print(f"  λ-tolerance : {lam} m\n")
    print(f"  {'Beacon':8} {'Pos':<14} {'PR (dBm)':>10} {'Loss (dB)':>11} {'d (m)':>9}")
    print("  " + "-"*54)
    for b in parsed:
        print(f"  {b['id']:8} ({b['x']},{b['y']}){'':<8} {b['pr_dBm']:>10.2f} {b['loss_dB']:>11.2f} {b['d']:>9.4f}")

    parsed = apply_lambda(parsed, lam)

    ds     = [b["d"] for b in parsed]
    if max(ds) - min(ds) < lam:
        print("\n  All distances equal → circumcenter (equidistant case)...")
        cc = circumcenter(parsed)
        if cc:
            print(f"\n  ✓ Target: ({cc[0]:.4f}, {cc[1]:.4f}) m")
            return cc

    # ── Least-squares multilateration ──
    x0 = np.mean([b["x"] for b in parsed])
    y0 = np.mean([b["y"] for b in parsed])
    res = least_squares(rss_residuals, [x0, y0], args=(parsed,))
    xh, yh = res.x

    print(f"\n Target: ({xh:.4f}, {yh:.4f}) m")
    print("\n  Verification:")
    print(f"  {'Beacon':8} {'d_measured':>12} {'d_computed':>12} {'error':>10}")
    print("  " + "-"*44)
    for b in parsed:
        dc  = np.sqrt((xh-b["x"])**2 + (yh-b["y"])**2)
        err = dc - b["d"]
        print(f"  {b['id']:8} {b['d']:>12.4f} {dc:>12.4f} {err:>10.4f}")

    return xh, yh


# ══════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    rss_solve()