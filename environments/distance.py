# environments/distance.py

import numpy as np
from filters.filter_design import design_lowpass
from filters.apply_filter import apply_frequency_filter
from dsp.utils import next_pow2


def simulate_distance(x, fs, distance_m=10.0, max_distance=50.0, strength=1.0):
    """
    Simulate the effect of listening to a sound source at a given distance.

    Models:
      - amplitude attenuation (approx inverse distance)
      - mild high-frequency roll-off due to air absorption

    Args:
        x : input mono audio signal (1D np.ndarray)
        fs : sampling rate (Hz)
        distance_m : distance from source in meters
        max_distance: clamp for distance in model (for sanity)
        strength : scales how strong the spectral effect is (>= 0)

    Returns:
        y : processed signal
    """
    x = np.asarray(x, dtype=np.float32)

    # clamp distance to sensible range
    d = float(distance_m)
    if d < 0:
        d = 0.0
    d = min(d, max_distance)

    # amp attenuation
    # a(d) ~ 1 / (1 + d / d0)
    d0 = 1.0  # reference distance (1 meter)
    attenuation = 1.0 / (1.0 + d / d0)

    # Distance-dependent low-pass cutoff
    # close distance, keep alm full bandwidth
    # max_distance, drop to a few kHz

    # Nyquist limit
    nyquist = fs / 2.0

    # Reasonable min/max cutoffs
    cutoff_near = min(0.9 * nyquist, 16000.0)   # very close
    cutoff_far  = 3000.0                        # very far

    # Normalize distance to [0, 1]
    beta = d / max_distance  # 0 = near, 1 = far

    # Interpolate cutoff- more weight toward far cutoff as distance grows
    cutoff = cutoff_near * (1.0 - beta) + cutoff_far * beta

    # Scale spectral strength
    cutoff = cutoff / max(1e-6, strength)

    # trans w (rolloff)
    # kinda narrow band, so HF loss is noticeable but not super extreme
    base_rolloff = 2000.0
    rolloff = base_rolloff + 2000.0 * beta * strength

    # Use design_lowpass to create low-pass mask
    N_fft = next_pow2(len(x))
    H = design_lowpass(fs, cutoff_hz=cutoff, N_fft=N_fft, rolloff_hz=rolloff)

    y = apply_frequency_filter(x, fs, H)

    #  Apply amplitude attenuation last
    y = attenuation * y

    return y
