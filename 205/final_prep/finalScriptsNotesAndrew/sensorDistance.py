# =============================================================================
# find_distance.py
# Modular script to find the maximum transmission distance
# given a path loss model, transmit power, receiver sensitivity,
# and required link reliability (probability of connection).
#
# Units : distance in METERS, power in dBm, path loss in dB
# =============================================================================

from math import log10, pow as mpow
from scipy.stats import norm
import math

# =============================================================================
# UTILITY
# =============================================================================

def watts_to_dBm(power_watts):
    """Convert transmit power from Watts to dBm."""
    return 10 * log10(power_watts * 1000)

def dBm_to_watts(power_dBm):
    """Convert power from dBm to Watts."""
    return 10 ** (power_dBm / 10) / 1000

# =============================================================================
# PATH LOSS MODELS
# Each function takes:
#   d      : distance in meters
#   params : dictionary of model-specific parameters
# Returns:
#   mean path loss in dB  (shadowing NOT included here — added in solver)
# =============================================================================

def log_normal_simple(d, params):
    """
    Simple log-normal path loss (Q2 model):
        loss(d) = A + B * log10(d)

    params keys: A, B
    Example from Q2: A=25, B=30
    """
    A = params["A"]
    B = params["B"]
    return A + B * log10(d)

def dual_slope(d, params):
    """
    Dual-slope path loss model (Q1 model):
        Branch 1 (d0 < d <= db):  l(d0) + 10*n1*log10(d/d0)
        Branch 2 (d  > db)      :  l(d0) + 10*n1*log10(db/d0) + 10*n2*log10(d/db)

    l(d0) is the free-space path loss at reference distance d0:
        l(d0) = 20*log10(4*pi*d0 / lambda)

    params keys: d0, db, n1, n2, freq_Hz
    """
    d0      = params["d0"]
    db      = params["db"]
    n1      = params["n1"]
    n2      = params["n2"]
    lam     = 3e8 / params["freq_Hz"]
    l_d0    = 20 * log10(4 * math.pi * d0 / lam)
    if d <= db:
        return l_d0 + 10 * n1 * log10(d / d0)
    else:
        return (l_d0
                + 10 * n1 * log10(db / d0)
                + 10 * n2 * log10(d / db))

# ── Register all models here ──────────────────────────────────────────────────
PATH_LOSS_MODELS = {
    "log_normal_simple": log_normal_simple,
    "dual_slope":        dual_slope,
}

# =============================================================================
# CONFIGURATION  — edit these values to match your problem
# =============================================================================

SELECTED_MODEL  = "log_normal_simple"   # <-- switch model here

PARAMS = {
    # --- log_normal_simple (Q2) ---
    "A":       25,          # constant offset (dB)
    "B":       30,          # log coefficient (dB/decade)

    # --- dual_slope (Q1) ---
    "d0":      10,          # reference distance (m)
    "db":      1200,        # breakpoint distance (m)
    "n1":      2.3,         # near-field path loss exponent
    "n2":      3.9,         # far-field path loss exponent
    "freq_Hz": 1.9e9,       # carrier frequency (Hz)
}

# ── Transmitter & link settings ───────────────────────────────────────────────
Pt_dBm          = 5          # transmit power (dBm) — use watts_to_dBm() if needed
SENSITIVITY_dBm = -50        # receiver sensitivity threshold (dBm)
RELIABILITY     = 0.95       # required P(connection), e.g. 0.95 = 95%

# ── Shadowing X_σ ~ G(mean, variance) ────────────────────────────────────────
SHADOW_MEAN     = 0          # mean of shadowing term (dB), typically 0
SHADOW_VAR      = 16         # variance of shadowing term (dB²), σ² = 16 → σ = 4

# ── Distance search range (meters) ───────────────────────────────────────────
D_MIN           = 1          # minimum search distance (m)
D_MAX           = 100_000   # maximum search distance (m)
D_RESOLUTION    = 0.01       # search step size (m) — reduce for higher precision

# =============================================================================
# CORE SOLVER
# =============================================================================

def compute_link_margin(Pt_dBm, sensitivity_dBm):
    """
    Available link margin = Pt - Sensitivity (dB).
    This is the max path loss the link can tolerate.
    """
    return Pt_dBm - sensitivity_dBm

def required_shadowing_margin(reliability, shadow_mean, shadow_var):
    """
    For P(Xσ <= margin) = reliability, solve for margin using the
    inverse CDF (ppf) of the Gaussian.
    Returns the shadowing margin that must be subtracted from the
    total link budget so the link holds with 'reliability' probability.
    """
    sigma  = math.sqrt(shadow_var)
    margin = norm.ppf(reliability, loc=shadow_mean, scale=sigma)
    return margin

def find_max_distance(model_fn, params,
                       link_budget_dB, shadow_margin_dB,
                       d_min, d_max, resolution):
    """
    Binary search for the largest d where:
        mean_path_loss(d) + shadow_margin <= link_budget

    Returns max distance in meters, or None if no valid distance found.
    """
    effective_budget = link_budget_dB - shadow_margin_dB

    # Quick sanity check at d_min
    if model_fn(d_min, params) > effective_budget:
        return None  # Link fails even at the minimum distance

    lo, hi = d_min, d_max
    while (hi - lo) > resolution:
        mid = (lo + hi) / 2
        if model_fn(mid, params) <= effective_budget:
            lo = mid   # still within budget — push farther
        else:
            hi = mid   # over budget  — pull closer
    return lo

# =============================================================================
# MAIN
# =============================================================================

def main():
    model_fn = PATH_LOSS_MODELS[SELECTED_MODEL]
    sigma    = math.sqrt(SHADOW_VAR)

    # ── Step 1 : link budget ──────────────────────────────────────────────────
    link_budget = compute_link_margin(Pt_dBm, SENSITIVITY_dBm)

    # ── Step 2 : shadowing margin for required reliability ────────────────────
    shadow_margin = required_shadowing_margin(RELIABILITY,
                                               SHADOW_MEAN,
                                               SHADOW_VAR)

    # ── Step 3 : binary search for max distance ───────────────────────────────
    d_max_m = find_max_distance(model_fn, PARAMS,
                                 link_budget, shadow_margin,
                                 D_MIN, D_MAX, D_RESOLUTION)

    # ── Results ───────────────────────────────────────────────────────────────
    print("=" * 52)
    print(f"  Model selected    : {SELECTED_MODEL}")
    print(f"  Transmit power    : {Pt_dBm:.2f} dBm")
    print(f"  Rx sensitivity    : {SENSITIVITY_dBm:.2f} dBm")
    print(f"  Link budget       : {link_budget:.2f} dB")
    print(f"  Shadowing σ       : {sigma:.2f} dB  (variance={SHADOW_VAR})")
    print(f"  Shadowing margin  : {shadow_margin:.4f} dB  (for {RELIABILITY*100:.1f}% reliability)")
    print(f"  Effective budget  : {link_budget - shadow_margin:.4f} dB")
    print("=" * 52)
    if d_max_m is None:
        print("  ✗ Link cannot be established at any distance.")
    else:
        print(f"  ✓ Max distance     : {d_max_m:.2f} m")
        if d_max_m >= 1000:
            print(f"                     ({d_max_m/1000:.4f} km)")
    print("=" * 52)

if __name__ == "__main__":
    main()
