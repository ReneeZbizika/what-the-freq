# dsp/fft_utils.py
import numpy as np

def next_pow2(n: int) -> int:
    """Return the next power of 2 >= n."""
    return 1 if n <= 1 else 2**int(np.ceil(np.log2(n)))


def get_window(window, N):
    """Internal: return a window array of length N."""
    if window is None or window == 'rect':
        return np.ones(N)
    elif window == 'hann' or window == 'hanning':
        return np.hanning(N)
    else:
        raise ValueError(f"Unsupported window type: {window}")


def compute_spectrum(x, fs, n_fft=None, window='hann'):
    """
    Compute the one-sided complex spectrum and magnitude

    Args:
        x : time-domain signal (1D np.ndarray)
        fs : sample rate (Hz)
        n_fft : FFT size (if None, use len(x))
        window : 'hann' or None/'rect'

    Returns:
        freqs : frequency bins (Hz), shape (n_fft//2,)
        X_pos : complex spectrum (one-sided)
        mag : magnitude spectrum (linear)
        mag_db : magnitude in dB (20*log10(mag + eps))
    """
    x = np.asarray(x, dtype=np.float32)

    if n_fft is None:
        n_fft = len(x)

    # Zero pad or truncate
    if len(x) < n_fft:
        x = np.pad(x, (0, n_fft - len(x)))
    else:
        x = x[:n_fft]

    w = get_window(window, n_fft)
    xw = x * w

    # Use rfft for real input: returns n_fft//2 + 1 bins (0..Nyquist)
    X = np.fft.rfft(xw, n=n_fft)

    # Corresponding frequencies (for rfft)
    freqs = np.fft.rfftfreq(n_fft, d=1.0/fs)

    mag = np.abs(X)
    eps = 1e-12
    mag_db = 20 * np.log10(mag + eps)

    return freqs, X, mag, mag_db


def power_spectrum(x, fs, n_fft=None, window='hann'):
    """
    Estimate one-sided power spectral density (PSD) via periodogram.

    Returns:
        freqs : frequency bins (Hz)
        psd   : power spectral density (power / Hz)
    """
    x = np.asarray(x, dtype=np.float32)

    if n_fft is None:
        n_fft = len(x)

    # Zero pad or truncate
    if len(x) < n_fft:
        x = np.pad(x, (0, n_fft - len(x)))
    else:
        x = x[:n_fft]

    w = get_window(window, n_fft)
    xw = x * w

    # rfft: one-sided
    X = np.fft.rfft(xw, n=n_fft)
    freqs = np.fft.rfftfreq(n_fft, d=1.0/fs)

    # Window energy
    win_energy = np.sum(w**2)

    # Standard PSD scaling: |X|^2 / (fs * sum(w^2))
    psd = (np.abs(X)**2) / (fs * win_energy)

    return freqs, psd
