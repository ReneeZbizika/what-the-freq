import numpy as np

def apply_frequency_filter(x, fs, H):
    """
    Apply a frequency-domain magnitude response H (one-sided)
    to a time-domain signal x. Uses rFFT/IFFT.

    Args:
        x : time-domain signal (1D)
        fs: sample rate
        H : magnitude response, shape (N_fft//2 + 1,)

    Returns:
        y : filtered time-domain signal
    """
    x = np.asarray(x, dtype=np.float32)
    N_fft = len(H)*2 - 2  # invert rFFT size formula

    # Zero-pad to FFT length
    if len(x) < N_fft:
        x_pad = np.pad(x, (0, N_fft - len(x)))
    else:
        x_pad = x[:N_fft]

    # FFT
    X = np.fft.rfft(x_pad)

    # Apply magnitude mask (zero-phase filter)
    Y = X * H

    # IFFT
    y = np.fft.irfft(Y)

    # Trim back to original length
    y = y[:len(x)]

    # Normalize (optional)
    peak = np.max(np.abs(y))
    if peak > 0:
        y = y / peak

    return y