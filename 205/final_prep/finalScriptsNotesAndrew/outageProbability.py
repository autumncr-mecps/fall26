import math
from scipy import stats

# ============================================================
# Utility Functions
# ============================================================

def watts_to_dBm(power_watts):
    """Convert power in Watts to dBm."""
    return 10 * math.log10(power_watts * 1000)

def dBm_to_watts(power_dBm):
    """Convert power in dBm to Watts."""
    return 10 ** (power_dBm / 10) / 1000


# ============================================================
# Path Loss Models
# To add a new model, define a function below with the
# signature: my_model(d, freq_hz, **params) -> float (dB)
# Then register it in PATH_LOSS_MODELS dict and select it
# via SELECTED_MODEL at the bottom.
# ============================================================

def free_space_path_loss(d, freq_hz, **kwargs):
    """
    Free-Space Path Loss (Friis).
      d        : distance in meters
      freq_hz  : carrier frequency in Hz
    Returns path loss in dB.
    """
    c = 3e8  # speed of light (m/s)
    wavelength = c / freq_hz
    return 20 * math.log10((4 * math.pi * d) / wavelength)


def dual_slope_path_loss(d, freq_hz, d0, db, n1, n2, **kwargs):
    """
    Dual-slope (piecewise) path loss model.
      d        : distance in meters
      freq_hz  : carrier frequency in Hz
      d0       : reference distance in meters
      db       : breakpoint distance in meters
      n1       : path loss exponent for d0 < d <= db
      n2       : path loss exponent for d > db
    Returns mean path loss in dB (shadowing X_sigma applied separately).

    L(d) = l(d0) + 10*n1*log10(d/d0)                              for d0 < d <= db
    L(d) = l(d0) + 10*n1*log10(db/d0) + 10*n2*log10(d/db)        for d  > db
    where l(d0) is the free-space path loss at d0.
    """
    l_d0 = free_space_path_loss(d0, freq_hz)

    if d <= d0:
        return l_d0
    elif d <= db:
        return l_d0 + 10 * n1 * math.log10(d / d0)
    else:
        return (l_d0
                + 10 * n1 * math.log10(db / d0)
                + 10 * n2 * math.log10(d  / db))


def log_distance_path_loss(d, freq_hz, d0, n, **kwargs):
    """
    Single-slope log-distance path loss model.
      d        : distance in meters
      freq_hz  : carrier frequency in Hz
      d0       : reference distance in meters
      n        : path loss exponent
    Returns mean path loss in dB.

    L(d) = l(d0) + 10*n*log10(d/d0)
    """
    l_d0 = free_space_path_loss(d0, freq_hz)
    if d <= d0:
        return l_d0
    return l_d0 + 10 * n * math.log10(d / d0)


# Register all available models here
PATH_LOSS_MODELS = {
    "dual_slope"    : dual_slope_path_loss,
    "log_distance"  : log_distance_path_loss,
    "free_space"    : free_space_path_loss,
}


# ============================================================
# Configuration  —  change any value here
# ============================================================

# --- Select the path loss model ---
SELECTED_MODEL = "dual_slope"   # "dual_slope" | "log_distance" | "free_space"

# --- System parameters ---
FREQ_HZ             = 5.8e9     # Carrier frequency in Hz  (1.9 GHz)
TX_POWER_WATTS      = 2        # Transmit power in Watts
DISTANCE_M          = 1500      # Distance to sensor in meters  (5 km)
OUTAGE_THRESHOLD_DBM = -98      # Received power outage threshold (dBm)

# --- Channel / path-loss model parameters ---
D0  = 1      # Reference distance              (meters)
DB  = 500    # Breakpoint distance             (meters, dual-slope only)
N1  = 2.0     # Path-loss exponent, near zone   (dual-slope / log-distance)
N2  = 3.5     # Path-loss exponent, far zone    (dual-slope only)
N   = N1      # Exponent alias for log-distance model

# --- Shadowing:  X_sigma ~ Gaussian(SHADOW_MEAN, SHADOW_VAR) ---
SHADOW_MEAN = 0
SHADOW_VAR  = 9               # variance in dB^2  =>  std = 5 dB
SHADOW_STD  = math.sqrt(SHADOW_VAR)


# ============================================================
# Outage Probability Calculation
# ============================================================

def compute_outage_probability(
        selected_model      = SELECTED_MODEL,
        freq_hz             = FREQ_HZ,
        tx_power_watts      = TX_POWER_WATTS,
        distance_m          = DISTANCE_M,
        outage_threshold_dBm = OUTAGE_THRESHOLD_DBM,
        d0=D0, db=DB, n1=N1, n2=N2, n=N,
        shadow_mean=SHADOW_MEAN, shadow_std=SHADOW_STD):
    """
    Compute probability of outage.

    Received power (dBm):
        Pr = Pt_dBm - L(d) - X_sigma

    Outage condition:
        Pr < outage_threshold_dBm
        => X_sigma > Pt_dBm - L(d) - outage_threshold_dBm

    Since X_sigma ~ N(shadow_mean, shadow_std^2):
        P(outage) = Q( (margin - shadow_mean) / shadow_std )
                  = 1 - Phi( z )
    """

    # Convert transmit power to dBm
    tx_dBm = watts_to_dBm(tx_power_watts)

    # Look up and call the selected path loss model
    if selected_model not in PATH_LOSS_MODELS:
        raise ValueError(f"Unknown model '{selected_model}'. "
                         f"Choose from: {list(PATH_LOSS_MODELS.keys())}")

    model_params = dict(d0=d0, db=db, n1=n1, n2=n2, n=n)
    mean_L_dB = PATH_LOSS_MODELS[selected_model](
                    distance_m, freq_hz, **model_params)

    # Mean received power (dBm) — before shadowing
    mean_rx_dBm = tx_dBm - mean_L_dB

    # Link margin = how far mean Pr is above the outage threshold
    margin = mean_rx_dBm - outage_threshold_dBm

    # Z-score for the Q-function
    z = (margin - shadow_mean) / shadow_std

    # P(outage) = 1 - Phi(z)  [right-tail probability]
    p_outage = 1 - stats.norm.cdf(z)

    # ---- Print results ----
    sep = "=" * 56
    print(sep)
    print("   Wireless Network Outage Probability Calculator")
    print(sep)
    print(f"  Path loss model   : {selected_model}")
    print(f"  Frequency         : {freq_hz/1e9:.3f} GHz")
    print(f"  Distance          : {distance_m:,} m  ({distance_m/1000:.2f} km)")
    print(f"  Tx Power          : {tx_power_watts} W  =  {tx_dBm:.2f} dBm")
    print("-" * 56)
    print(f"  l(d0={d0}m)         : {free_space_path_loss(d0, freq_hz):.2f} dB")
    print(f"  Mean path loss    : {mean_L_dB:.2f} dB")
    print(f"  Mean Rx power     : {mean_rx_dBm:.2f} dBm")
    print(f"  Outage threshold  : {outage_threshold_dBm} dBm")
    print(f"  Shadowing std (σ) : {shadow_std:.2f} dB")
    print(f"  Link margin       : {margin:.2f} dB")
    print(f"  Z-score (z=margin/σ): {z:.4f}")
    print("-" * 56)
    print(f"  P(outage)         : {p_outage:.6f}  ({p_outage * 100:.4f} %)")
    print(sep)

    return p_outage


# ============================================================
# Entry Point
# ============================================================

if __name__ == "__main__":
    p = compute_outage_probability()
