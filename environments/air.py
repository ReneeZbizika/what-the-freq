# environments/air.py

import numpy as np

from filters.filter_design import design_lowpass
from filters.apply_filter import apply_frequency_filter

from dsp.utils import next_pow2

def simulate_air_absorption(x, fs, amount=0.5, strength=1.0):
    """
    Simulate frequency-dependent absorption in air without distance-based
    amplitude attenuation.

    Args:
        x : input mono signal (1D np.ndarray)
        fs : sample rate (Hz)
        amount  : [0, 1] how strong is the absorption
                  0 -> almost flat (minimal roll-off)
                  1.0 -> noticeable high-frequency loss
        strength: extra multiplier on effect intensity

    Returns:
        y : processed signal
    """
    x = np.asarray(x, dtype=np.float32)

    # Clamp amount
    a = float(amount)
    a = max(0.0, min(a, 1.0))

    # FFT size
    N_fft = next_pow2(len(x))

    nyquist = fs / 2.0

    # At low amount, keep almost entire band; at high amount, drop cutoff
    cutoff_min = 3000.0
    cutoff_max = min(0.95 * nyquist, 18000.0)

    cutoff = cutoff_max * (1.0 - a) + cutoff_min * a
    cutoff /= max(1e-6, strength)

    # Transition width: modest
    base_rolloff = 1500.0
    rolloff = base_rolloff + 1500.0 * a * strength

    H = design_lowpass(fs, cutoff_hz=cutoff, N_fft=N_fft, rolloff_hz=rolloff)

    y = apply_frequency_filter(x, fs, H)

    return y
