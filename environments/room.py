# environments/room.py
import numpy as np
import soundfile as sf
from dsp.utils import next_pow2


mat_coeffs = {"wood" : 0.5,
              "marble": 0.7}

SYNTH_PRESETS = {
    "Small Carpet Studio": dict(
        room_dims=(3.0, 3.0, 2.0),
        early_reflections=2,
        absorption=0.75,
        T60_method="auto",
    ),
    "Medium Marble Room": dict(
        room_dims=(8.0, 5.0, 3.0),
        early_reflections=4,
        absorption=0.01,
        T60_method="auto",
    ),
    "Large Marble Room": dict(
        room_dims=(25.0, 23.0, 20.0),
        early_reflections=8,
        absorption=0.01,
        T60_method="auto",
    ),
    "Large Wood Hall": dict(
        room_dims=(20.0, 30.0, 20.0),
        early_reflections=8,
        absorption=0.2,
        T60_method="auto",
    ),
}

def generate_synthetic_rir_updated(
    fs,
    room_dims=(5.0, 4.0, 3.0),   # (Lx, Ly, Lz) meters
    early_reflections=4,
    absorption=0.2,              # 0 = reflective, 1 = heavily absorptive
    T60_manual=None,             # use if custom T60 value is provided
    T60_method="auto",           # "auto", "sabine", "eyring"
):
    """
    Synthetic RIR with:
      - Early reflections
      - Subband-dependent decay (frequency-dependent T60)
      - Absorption coefficient
      - Automatic/manual T60 calculation
    """
    x_len, y_len, z_len = room_dims
    V = x_len * y_len * z_len                 # volume
    Sa = 2 * (x_len*y_len + x_len*z_len + y_len*z_len)  # surface area

    alpha = np.clip(absorption, 1e-6, 0.999999)  # avoid log(0) / 1

    # --- T60 helpers ---
    def sabine_T60():
        A = Sa * alpha
        return 0.161 * V / max(A, 1e-6)

    def eyring_T60():
        return 0.161 * V / (-Sa * np.log(1 - alpha))

    # --- Decide T60 ---
    if T60_manual is not None:
        T60 = T60_manual
    else:
        if T60_method == "sabine":
            T60 = sabine_T60()
        elif T60_method == "eyring":
            T60 = eyring_T60()
        else:  # "auto"
            if alpha < 0.2:
                T60 = sabine_T60()
            else:
                T60 = eyring_T60()

    # clamp T60 to reasonable bounds
    T60 = float(np.clip(T60, 0.025, 15.0))

    # IR length
    rir_length_sec = T60 * 1.2
    N = int(fs * rir_length_sec)
    t = np.linspace(0, rir_length_sec, N, endpoint=False)

    # init RIR: direct sound at t=0
    rir = np.zeros(N, dtype=np.float32)
    rir[0] = 1.0

    # --- Early reflections ---
    # simple heuristic: delay depends on room size
    base_delay = 0.01 + 0.002 * np.mean(room_dims)
    for i in range(early_reflections):
        idx = int(fs * (i + 1) * base_delay)
        if idx < N:
            # absorption reduces reflection strength
            amp = (0.7 ** (i + 1)) * (1.0 - absorption)
            rir[idx] += amp

    # --- Late tail noise ---
    tail = np.random.randn(N).astype(np.float32)
    tail_fft = np.fft.rfft(tail)
    freqs = np.fft.rfftfreq(N, 1/fs)

    # octave-like bands
    bands = {
        "low":   (0, 400),
        "mid":   (400, 1500),
        "high":  (1500, 5000),
        "vhigh": (5000, fs/2),
    }

    band_ffts = {b: np.zeros_like(tail_fft) for b in bands}
    for b, (fmin, fmax) in bands.items():
        mask = (freqs >= fmin) & (freqs < fmax)
        band_ffts[b][mask] = tail_fft[mask]

    # Subband-dependent T60 scaling
    T60_band = {
        "low":   T60 * (1 - 0.3*absorption),
        "mid":   T60 * (1 - 0.5*absorption),
        "high":  T60 * (1 - 0.7*absorption),
        "vhigh": T60 * (1 - 0.9*absorption),
    }

    for b in bands:
        T60b = np.clip(T60_band[b], 0.05, None)
        decay_env = np.exp(-6.91 * t / T60b)
        band_time = np.fft.irfft(band_ffts[b], n=N)
        rir += band_time * decay_env * 0.2

    # normalize
    rir /= np.max(np.abs(rir)) + 1e-8

    return rir.astype(np.float32)

def generate_synthetic_rir(fs, room_size=5.0, T60=0.8, early_reflections=4):
    """
    Generate a simple synthetic RIR with:
      - a few early reflections (discrete echoes)
      - a late exponentially decaying noisy tail

    Args:
        fs : sample rate (Hz)
        room_size : controls spacing of early reflections (meters-ish)
        T60 : decay time in seconds (time until reverb decays by 60 dB)
        early_reflections: number of early reflections

    Returns:
        rir : 1D synthetic impulse response
    """
    # Length of IR based on decay time
    rir_length_sec = T60 * 1.2  # a bit longer than T60
    N = int(fs * rir_length_sec)

    t = np.linspace(0, rir_length_sec, N, endpoint=False)

    # Late reverb tail: decaying noise
    decay = np.exp(-3.0 * t / T60)  # -60 dB at t = T60
    tail = np.random.randn(N).astype(np.float32) * decay

    rir = np.zeros_like(tail)

    # Direct sound impulse at t=0
    rir[0] = 1.0

    # Early reflections at discrete delays
    # Space them based on "room_size" in a rough way
    base_delay = 0.01 + 0.002 * room_size  # about 10–20 ms scale

    for i in range(early_reflections):
        delay_time = base_delay * (i + 1)
        idx = int(delay_time * fs)
        if idx < N:
            amp = (0.7 ** (i + 1))  # exponentially decreasing
            rir[idx] += amp

    # Add the decaying noisy tail
    rir += tail * 0.3  # scale tail for realism

    # Normalize
    peak = np.max(np.abs(rir))
    if peak > 0:
        rir = rir / peak

    return rir.astype(np.float32)


def load_rir(path):
    """
    Load a room impulse response (RIR) from disk and return (rir, fs).

    The RIR is converted to mono and normalized.
    """
    rir, fs = sf.read(path)
    rir = rir.astype(np.float32)

    # Stereo -> mono
    if rir.ndim > 1:
        rir = rir.mean(axis=1)

    # Normalize to [-1, 1]
    peak = np.max(np.abs(rir))
    if peak > 0:
        rir = rir / peak

    return rir, fs


def fft_convolve(x, h):
    """
    Linear convolution via FFT (one-shot overlap-save style).
    x: input signal
    h: impulse response
    Returns y = x * h (full convolution).
    """
    x = np.asarray(x, dtype=np.float32)
    h = np.asarray(h, dtype=np.float32)

    N = len(x)
    M = len(h)
    L = N + M - 1

    # Choose FFT size as next power of 2 >= L
    N_fft = next_pow2(L)

    # Pad both
    X = np.fft.rfft(np.pad(x, (0, N_fft - N)))
    H = np.fft.rfft(np.pad(h, (0, N_fft - M)))

    Y = X * H
    y_full = np.fft.irfft(Y, n=N_fft)

    # Trim to linear convolution length
    y = y_full[:L]

    return y.astype(np.float32)


def apply_rir(x, fs, rir_path=None, rir=None, normalize=True):
    """
    Apply room reverberation using a real RIR.

    Args:
        x         : dry input signal
        fs        : sample rate of x
        rir_path  : path to RIR file (if provided, overrides `rir`)
        rir       : RIR array (if already loaded)
        normalize : if True, normalize output to avoid clipping

    Returns:
        y : reverberated signal
    """
    x = np.asarray(x, dtype=np.float32)

    if rir_path is not None:
        h, fs_rir = load_rir(rir_path)
        if fs_rir != fs:
            raise ValueError(
                f"Sample rate mismatch: audio fs={fs}, RIR fs={fs_rir}. "
                "Resample one of them before applying."
            )
    elif rir is not None:
        h = np.asarray(rir, dtype=np.float32)
    else:
        raise ValueError("apply_rir requires either rir_path or rir argument.")

    y = fft_convolve(x, h)

    if normalize:
        peak = np.max(np.abs(y))
        if peak > 0:
            y = y / peak

    return y
