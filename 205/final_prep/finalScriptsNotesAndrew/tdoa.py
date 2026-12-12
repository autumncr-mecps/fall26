"""
tdoa_solver.py
==============
Solve the Time Difference of Arrival (TDOA) / Multilateration problem
for n beacons in 2D.

INPUT_MODE flag
---------------
  "time"                       → beacon values are arrival times (seconds)
                                  distance = C * time
  "distance" / "meters" / "m"
  "dist" / "d" / "metre" / …  → beacon values are already distances (meters)
                                  no conversion needed

Each beacon dict may carry its own "mode" key to override the global flag.

λ (LAMBDA) tolerance
--------------------
  If |d_i - d_j| < LAMBDA (meters) for any pair, those two beacons are
  treated as having equal arrival distances (snapped together).
"""

import numpy as np
from scipy.optimize import least_squares

# ──────────────────────────────────────────────────────────
#  CONSTANTS
# ──────────────────────────────────────────────────────────
C = 3e8   # speed of light (m/s) — used only in "time" mode

# ──────────────────────────────────────────────────────────
#  CONFIGURATION  ← change these for each problem
# ──────────────────────────────────────────────────────────
INPUT_MODE = "time"      # "time"  |  "distance"/"meters"/"m"/"dist"/…

BEACONS = [
    # dict form — supports optional per-beacon "mode" override
    {"x":  0, "y": 10, "value": 37.26e-9},   # beacon 1  (t in seconds)
    {"x":  0, "y":  0, "value": 37.26e-9},   # beacon 2
    {"x": 20, "y":  0, "value": 37.26e-9},   # beacon 3

    # tuple form also accepted:  (x, y, value)
    # (0, 10, 37.26e-9),
]

LAMBDA = 0.01     # meters — snap tolerance for near-equal distances

# ──────────────────────────────────────────────────────────
#  MODULE 1  Normalise mode string
# ──────────────────────────────────────────────────────────
_DIST_ALIASES = {
    "distance", "dist", "d",
    "meters",   "meter",
    "metres",   "metre",
    "m",
}
_TIME_ALIASES = {
    "time", "t",
    "seconds", "second", "sec", "s",
    "nanoseconds", "nanosecond", "ns",
}

def normalise_mode(mode_str: str) -> str:
    """Return canonical 'time' or 'distance' from any recognised alias."""
    m = str(mode_str).strip().lower()
    if m in _DIST_ALIASES:
        return "distance"
    if m in _TIME_ALIASES:
        return "time"
    raise ValueError(
        f"Unknown input mode '{mode_str}'.\n"
        f"  Time aliases     : {sorted(_TIME_ALIASES)}\n"
        f"  Distance aliases : {sorted(_DIST_ALIASES)}"
    )

# ──────────────────────────────────────────────────────────
#  MODULE 2  Parse beacons → list of {"x", "y", "d", "label"}
# ──────────────────────────────────────────────────────────
def parse_beacons(beacons: list, default_mode: str = "time") -> list:
    """
    Accept beacons as:
      • dict  with keys "x", "y", "value" and optional "mode"
      • tuple / list of length 3: (x, y, value)   using default_mode

    Returns a list of dicts with "d" = distance in meters.
    """
    default_norm = normalise_mode(default_mode)
    parsed = []
    for i, b in enumerate(beacons):
        # ── unpack ────────────────────────────────────────
        if isinstance(b, dict):
            x    = float(b["x"])
            y    = float(b["y"])
            v    = float(b["value"])
            mode = normalise_mode(b.get("mode", default_norm))
        elif hasattr(b, "__len__") and len(b) == 3:
            x, y, v = float(b[0]), float(b[1]), float(b[2])
            mode = default_norm
        else:
            raise ValueError(
                f"Beacon {i}: expected dict or length-3 sequence, got {type(b)}"
            )
        # ── convert to meters ─────────────────────────────
        d = C * v if mode == "time" else v
        parsed.append({"x": x, "y": y, "d": d, "label": f"B{i+1}"})
    return parsed

# ──────────────────────────────────────────────────────────
#  MODULE 3  Lambda rounding
# ──────────────────────────────────────────────────────────
def apply_lambda(beacons: list, lam: float) -> list:
    """
    For every pair (i, j): if 0 < |d_i - d_j| < lam, snap d_j = d_i.
    Reports all snapped pairs.
    """
    b = [dict(bk) for bk in beacons]   # shallow copy
    snapped_any = False
    for i in range(len(b)):
        for j in range(i + 1, len(b)):
            diff = abs(b[i]["d"] - b[j]["d"])
            if 0 < diff < lam:
                if not snapped_any:
                    print("\n[λ-rounding] Pairs snapped to equal distance:")
                    snapped_any = True
                print(
                    f"  {b[i]['label']} & {b[j]['label']}: "
                    f"|Δd| = {diff:.6f} m  <  λ = {lam} m  → treated as equal"
                )
                b[j]["d"] = b[i]["d"]
    return b

# ──────────────────────────────────────────────────────────
#  MODULE 4  Circumcenter  (equidistant / all-equal case)
# ──────────────────────────────────────────────────────────
def circumcenter(beacons: list) -> np.ndarray:
    """
    Circumcenter of the first 3 non-collinear beacons.
    Falls back to centroid if all beacons are collinear.
    """
    ax, ay = beacons[0]["x"], beacons[0]["y"]
    bx, by = beacons[1]["x"], beacons[1]["y"]
    cx, cy = beacons[2]["x"], beacons[2]["y"]
    D = 2.0 * (ax*(by - cy) + bx*(cy - ay) + cx*(ay - by))
    if abs(D) < 1e-10:
        print("[circumcenter] Beacons are collinear → returning centroid.")
        return np.array([
            np.mean([b["x"] for b in beacons]),
            np.mean([b["y"] for b in beacons]),
        ])
    ux = (
        (ax**2 + ay**2) * (by - cy)
        + (bx**2 + by**2) * (cy - ay)
        + (cx**2 + cy**2) * (ay - by)
    ) / D
    uy = (
        (ax**2 + ay**2) * (cx - bx)
        + (bx**2 + by**2) * (ax - cx)
        + (cx**2 + cy**2) * (bx - ax)
    ) / D
    return np.array([ux, uy])

# ──────────────────────────────────────────────────────────
#  MODULE 5  TDOA residuals for least-squares
# ──────────────────────────────────────────────────────────
def tdoa_residuals(
    xy: np.ndarray,
    beacons: list,
    ref_idx: int = 0,
) -> list:
    """
    For each beacon j ≠ ref:
        residual_j = (‖xy − B_j‖ − ‖xy − B_ref‖) − (d_j − d_ref)

    With n beacons this gives (n−1) equations:
      n = 2 → 1 eq  (underdetermined in 2D — a hyperbola)
      n = 3 → 2 eq  (unique solution in 2D)
      n ≥ 4 → overdetermined → least-squares best fit
    """
    x, y   = xy
    B_ref  = beacons[ref_idx]
    r_ref  = np.hypot(x - B_ref["x"], y - B_ref["y"])
    residuals = []
    for j, b in enumerate(beacons):
        if j == ref_idx:
            continue
        r_j   = np.hypot(x - b["x"], y - b["y"])
        delta_meas  = b["d"]  - B_ref["d"]
        delta_model = r_j     - r_ref
        residuals.append(delta_model - delta_meas)
    return residuals

# ──────────────────────────────────────────────────────────
#  MODULE 6  Main solver
# ──────────────────────────────────────────────────────────
def tdoa_solve(
    beacons_raw : list,
    input_mode  : str   = "time",
    lam         : float = 0.01,
    ref_idx     : int   = 0,
    x0          = None,
) -> np.ndarray:
    """
    Estimate the 2-D position of the target node.

    Parameters
    ----------
    beacons_raw : list of dicts or (x, y, value) tuples
    input_mode  : global mode flag — "time" or distance alias
    lam         : lambda tolerance (meters)
    ref_idx     : which beacon to use as reference for TDOA pairs
    x0          : initial guess [x, y]; defaults to beacon centroid
    """
    # 1 ▸ Parse ────────────────────────────────────────────
    beacons   = parse_beacons(beacons_raw, input_mode)
    mode_norm = normalise_mode(input_mode)

    print("=" * 55)
    print(f"  TDOA Solver  |  input mode = {mode_norm.upper()}")
    print("=" * 55)
    for b in beacons:
        raw = next(
            (r["value"] for r in beacons_raw
             if isinstance(r, dict)
             and r["x"] == b["x"] and r["y"] == b["y"]),
            "—"
        )
        print(
            f"  {b['label']}: ({b['x']:6.2f}, {b['y']:6.2f})  "
            f"d = {b['d']:.6f} m"
        )

    # 2 ▸ Lambda rounding ──────────────────────────────────
    beacons = apply_lambda(beacons, lam)

    # 3 ▸ Equidistant short-circuit ────────────────────────
    unique_d = {round(b["d"], 10) for b in beacons}
    if len(unique_d) == 1:
        print("\n[solver] All distances equal → equidistant case.")
        print("         Using circumcenter …")
        pos = circumcenter(beacons)
        _print_result(pos, beacons)
        return pos

    # 4 ▸ Nonlinear least-squares ──────────────────────────
    if x0 is None:
        x0 = [
            np.mean([b["x"] for b in beacons]),
            np.mean([b["y"] for b in beacons]),
        ]
    result = least_squares(
        tdoa_residuals, x0,
        args=(beacons, ref_idx),
        method="lm",
    )
    pos = result.x
    _print_result(pos, beacons, residual=np.linalg.norm(result.fun))
    return pos

def _print_result(pos, beacons, residual=None):
    print(f"\nTarget position : ({pos[0]:.4f},  {pos[1]:.4f}) m")
    if residual is not None:
        print(f"     Residual norm   : {residual:.6f} m")
    print("\n  Verification — distances from solved position:")
    for b in beacons:
        dist = np.hypot(pos[0] - b["x"], pos[1] - b["y"])
        print(f"    {b['label']} at ({b['x']:.1f},{b['y']:.1f}):  "
              f"computed = {dist:.4f} m  |  input d = {b['d']:.4f} m  "
              f"|  err = {abs(dist - b['d']):.6f} m")
    print("=" * 55)

# ──────────────────────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    tdoa_solve(BEACONS, input_mode=INPUT_MODE, lam=LAMBDA)