# environments/underwater.py

import numpy as np
import matplotlib.pyplot as plt
import soundfile as sf

from filters.filter_design import design_lowpass
from filters.apply_filter import apply_frequency_filter

from dsp.utils import next_pow2

def simulate_underwater(x, fs, depth=0.5, strength=1.0):
    """
    TODO: Apply an underwater acoustic effect using frequency-domain filtering.

    Args:
        x : input mono audio signal
        fs : sampling rate (Hz)
        depth : 0 to 1 (0 = mild filtering, 1 = deep underwater)
        strength : scalar multiplier for effect intensity

    Returns:
        y : processed underwater audio
    """
    x = np.asarray(x, dtype=np.float32)

    # choose fft size
    N_fft = next_pow2(len(x))

    # choose cutoff frequency, based on depth
    # max cutoff in shallow water
    f_max = 8000.0

    # Depth pushes cutoff more down
    k = 3.0 * strength
    cutoff = f_max / (1.0 + k * depth)

    # trans w
    rolloff = 500 + 1500 * depth * strength  # smoother at shallow depth

    # Use design_lowpass to create mask
    H = design_lowpass(fs, cutoff_hz=cutoff, N_fft=N_fft, rolloff_hz=rolloff)

    # Apply frequency-domain filter
    y = apply_frequency_filter(x, fs, H)

    return y