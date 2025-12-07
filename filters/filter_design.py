
import numpy as np

def _freq_grid(fs, N_fft):
    """Return frequency array for rFFT and angular frequencies."""
    freqs = np.fft.rfftfreq(N_fft, d=1.0/fs)
    return freqs

# ----------------------------------------------------------
# LOW-PASS FILTER
# ----------------------------------------------------------
def design_lowpass(fs, cutoff_hz, N_fft, rolloff_hz=200):
    """
    Create a smooth frequency-domain low-pass filter mask H[k].

    Args:
        fs         : sample rate (Hz)
        cutoff_hz  : -3 dB cutoff frequency
        N_fft      : FFT size
        rolloff_hz : width of transition band (Hz)

    Returns:
        H : magnitude response (0..1), shape = (N_fft//2 + 1,)
    """
    freqs = _freq_grid(fs, N_fft)

    H = np.zeros_like(freqs, dtype=np.float32)

    # smoothly roll off using a raised cosine in the transition band
    f1 = cutoff_hz - rolloff_hz/2
    f2 = cutoff_hz + rolloff_hz/2

    for i, f in enumerate(freqs):
        if f <= f1:
            H[i] = 1.0
        elif f >= f2:
            H[i] = 0.0
        else:
            # cosine interpolation (smooth)
            x = (f - f1) / (f2 - f1)
            H[i] = 0.5 * (1 + np.cos(np.pi * x))

    return H


# ----------------------------------------------------------
# HIGH-PASS FILTER
# ----------------------------------------------------------
def design_highpass(fs, cutoff_hz, N_fft, rolloff_hz=200):
    """
    Create a smooth high-pass filter mask H[k].

    Args:
        fs         : sample rate
        cutoff_hz  : -3 dB frequency
        N_fft      : FFT size
        rolloff_hz : transition width

    Returns:
        H : magnitude response (0..1)
    """
    freqs = _freq_grid(fs, N_fft)

    H = np.zeros_like(freqs, dtype=np.float32)

    f1 = cutoff_hz - rolloff_hz/2
    f2 = cutoff_hz + rolloff_hz/2

    for i, f in enumerate(freqs):
        if f <= f1:
            H[i] = 0.0
        elif f >= f2:
            H[i] = 1.0
        else:
            x = (f - f1) / (f2 - f1)
            H[i] = 0.5 * (1 - np.cos(np.pi * x))  # inverted lowpass

    return H


# ----------------------------------------------------------
# BAND-STOP FILTER
# ----------------------------------------------------------
def design_bandstop(fs, f_low, f_high, N_fft, rolloff_hz=200):
    """
    Smooth notch / band-stop filter.

    Args:
        f_low  : lower stop frequency
        f_high : upper stop frequency

    Returns:
        H : magnitude response
    """
    freqs = _freq_grid(fs, N_fft)

    H = np.ones_like(freqs, dtype=np.float32)

    a1 = f_low - rolloff_hz/2
    a2 = f_low + rolloff_hz/2
    b1 = f_high - rolloff_hz/2
    b2 = f_high + rolloff_hz/2

    for i, f in enumerate(freqs):
        # below notch
        if f <= a1:
            H[i] = 1.0
        # within rising into notch
        elif a1 < f <= a2:
            x = (f - a1) / (a2 - a1)
            H[i] = 1.0 - 0.5 * (1 - np.cos(np.pi * x))
        # inside full notch
        elif a2 < f <= b1:
            H[i] = 0.0
        # rising out of notch
        elif b1 < f <= b2:
            x = (f - b1) / (b2 - b1)
            H[i] = 0.5 * (1 - np.cos(np.pi * x))
        # above notch
        else:
            H[i] = 1.0

    return H