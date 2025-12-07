# game/audio/player.py

import sounddevice as sd
import numpy as np

def play_audio(x, fs):
    """
    Play audio array x at sampling rate fs.
    Blocks until playback finishes.
    """
    if x is None:
        return

    # Ensure float32
    x = np.asarray(x, dtype=np.float32)

    sd.stop()   # stop any existing audio
    sd.play(x, fs)
    sd.wait()
