# all figures saved to /figs
# utils/plotting.py

import numpy as np
import matplotlib.pyplot as plt
import librosa
import librosa.display

def plot_spectrogram(x, fs, ax, title="", cmap="magma"):
    """
    Plot spectrogram (log-magnitude) of a signal x on a provided Axes object.
    """
    # STFT → magnitude → dB
    S = np.abs(librosa.stft(x, n_fft=1024, hop_length=256, window='hann'))
    S_db = librosa.amplitude_to_db(S, ref=np.max)

    img = librosa.display.specshow(
        S_db,
        sr=fs,
        x_axis="time",
        y_axis="log",
        hop_length=256,
        cmap=cmap,
        ax=ax
    )
    ax.set_title(title)
    return img


def plot_comparison_spectrogram(x_orig, x_mod, fs, title_mod, savepath=None):
    """
    Create a side-by-side spectrogram comparison:
    Original (left) vs Modified (right)
    """
    fig, axs = plt.subplots(1, 2, figsize=(14, 5))

    plot_spectrogram(x_orig, fs, axs[0], title="Original Signal")
    img = plot_spectrogram(x_mod, fs, axs[1], title=title_mod)

    fig.colorbar(img, ax=axs, location="right", shrink=0.8, label="dB")

    plt.tight_layout()
    if savepath is not None:
        plt.savefig(savepath, dpi=150)
        print("Saved plot to:", savepath)

    plt.close(fig)
    
from dsp.utils import compute_spectrum

def plot_comparison_spectrum(x_orig, x_mod, fs, title_mod, savepath=None):
    """
    Side-by-side spectrum comparison of original vs modified signals.
    Uses the compute_spectrum() function from utils
    """
    # Use a fixed FFT size for consistency
    n_fft = 4096

    freqs, _, _, mag_db_orig = compute_spectrum(x_orig, fs, n_fft=n_fft)
    _, _, _, mag_db_mod      = compute_spectrum(x_mod,  fs, n_fft=n_fft)

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(freqs, mag_db_orig, label="Original", alpha=0.9)
    ax.plot(freqs, mag_db_mod,  label=title_mod, alpha=0.9)

    ax.set_title(f"Spectrum Comparison: {title_mod}")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude (dB)")
    ax.set_xlim(0, fs/2)
    ax.legend()
    ax.grid(True)

    if savepath is not None:
        import os
        dirname = os.path.dirname(savepath)
        if dirname != "" and not os.path.exists(dirname):
            os.makedirs(dirname, exist_ok=True)

        fig.savefig(savepath, dpi=150)
        print("Saved spectrum plot:", savepath)

    plt.close(fig)