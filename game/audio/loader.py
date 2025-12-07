# game/audio/loader.py

import numpy as np
import soundfile as sf

def load_audio(path):
    """
    Load a mono audio file and return (x, fs).

    Returns:
        x  : numpy array (float32)
        fs : sample rate
    """
    x, fs = sf.read(path)

    # Convert stereo → mono if needed
    if x.ndim == 2:
        x = x.mean(axis=1)

    return x.astype(np.float32), fs
