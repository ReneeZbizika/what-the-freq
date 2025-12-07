# Testing and Eval

# To assess the correctness and perceptual behavior of each acoustic environment simulation, 
# I performed three categories of evaluation:

# (1) subjective listening,

# (2) visual spectral/spectrogram analysis, and

# (3) computational benchmarking.

# These tests verify that each preset changes the signal in a way consistent 
# with known physical acoustic properties


import numpy as np
import matplotlib.pyplot as plt
import soundfile as sf
import librosa 
from utils.plotting import plot_comparison_spectrogram
from utils.plotting import plot_comparison_spectrum


# from load_audio.py import load_audio
from environments.underwater import simulate_underwater
# from utils.plotting import plot_spectrum, plot_spectrogram

def load_audio(filename):
  x, fs = sf.read(filename)
  x = x.astype(np.float32) # ecxplicitly enforce

# Convert to mono by averaging channels
  if x.ndim > 1:
      x = x[:, 0]

# Normalize to [-1, 1]
  peak = np.max(np.abs(x))
  if peak > 0:
      x = x / peak

  return x, fs


# TODO: CHOOSE AUDIO FILE
files = ["electricguitar", "oboe", "flute"]
name = files[0] # 0, 1, 2, etc...
x, fs = load_audio(f"assets/audio/{name}.wav") 

# TODO
depth_values = [0.2, 0.5, 0.8]

for d in depth_values:
    y = simulate_underwater(x, fs, depth=d, strength=1.0)
    out_name = f"outputs/{name}_underwater_depth{int(d*10)}.wav"
    sf.write(out_name, y, fs)
    print("Wrote:", out_name)
    
    # Plot
    plotpath = f"figs/{name}_underwater_depth{int(d*10)}.png"
    plot_comparison_spectrogram(
        x, y, fs,
        title_mod=f"Underwater (depth={d})",
        savepath=plotpath
    )
    plotpath_spec = f"figs/{name}_underwater_depth{int(d*10)}_spectrum.png"
    plot_comparison_spectrum(
        x, y, fs,
        title_mod=f"Underwater (depth={d})",
        savepath=plotpath_spec
    )
    

from environments.distance import simulate_distance

distances = [2, 10, 40]

for d in distances:
    y = simulate_distance(x, fs, distance_m=d)
    out_name = f"outputs/{name}_distance_{d}m.wav"
    sf.write(out_name, y, fs)
    print("Wrote:", out_name)
    
    # Plot
    plotpath = f"figs/{name}_distance_{d}m.png"
    plot_comparison_spectrogram(
        x, y, fs,
        title_mod=f"Distance {d} m",
        savepath=plotpath
    )
    plotpath_spec = f"figs/{name}_distance_{d}m_spectrum.png"
    plot_comparison_spectrum(
        x, y, fs,
        title_mod=f"Underwater (depth={d})",
        savepath=plotpath_spec
    )
    
    
from environments.air import simulate_air_absorption

amts = [0.1, 0.2, 0.8]

for a in amts:
    y = simulate_air_absorption(x, fs, amount=a)
    out_name = f"outputs/{name}_air_{int(a*10)}.wav"
    sf.write(out_name, y, fs)
    print("Wrote:", out_name)
    
    plotpath = f"figs/{name}_air_{int(a*10)}.png"
    plot_comparison_spectrogram(
        x, y, fs,
        title_mod=f"Air Absorption (amount={a})",
        savepath=plotpath
    )
    plotpath_spec = f"figs/{name}_air_{int(a*10)}_spectrum.png"
    plot_comparison_spectrum(
        x, y, fs,
        title_mod=f"Air Absorption (amount={a})",
        savepath=plotpath_spec
    )
    
    
# Test real RIR

# Load RIR
from environments.room import apply_rir

paths = ["h007_Bathroom_Small_41txts.wav", "h036_Bathroom_5txts.wav"]

for p in paths:
    rir, fs_rir = sf.read(f"rir/{p}")
    
    # Resample RIR if needed
    if fs_rir != fs:
        rir = librosa.resample(rir.astype(float), orig_sr=fs_rir, target_sr=fs).astype(np.float32)
        fs_rir = fs
        
    y_room = apply_rir(x, fs, rir = rir)
    out_name = f"outputs/{name}_room_{p}"
    sf.write(out_name, y_room, fs)
    print("Wrote:", out_name)
    
    plotpath = f"figs/{name}_room_{p}.png"
    plot_comparison_spectrogram(
        x, y_room, fs,
        title_mod=f"Room IR: {p}",
        savepath=plotpath
    )
    
    plotpath_spec = f"figs/{name}_room_{p}_spectrum.png"
    plot_comparison_spectrum(
        x, y, fs,
        title_mod=f"Room IR: {p}",
        savepath=plotpath_spec
    )


from environments.room import generate_synthetic_rir, fft_convolve

rooms = [[8.0, 1.2, 4], 
         [2.0, 1.2, 2]]
for r in rooms:
    roomsize, delay, echos = r[0], r[1], r[2]
    # roomsize = 8.0
    # delay = 1.2
    # echos = 4
    rir_syn = generate_synthetic_rir(fs, room_size=roomsize, T60=delay, early_reflections=echos)
    y_syn = fft_convolve(x, rir_syn)
    out_name = f"outputs/{name}_room_syn_{int(roomsize)}_{int(delay)}_{int(echos)}.wav"
    sf.write(out_name, y_room, fs)
    print("Wrote:", out_name)
    
    plotpath = f"figs/{name}_room_syn_{int(roomsize)}_{int(delay)}_{int(echos)}.png"
    plot_comparison_spectrogram(
        x, y_syn, fs,
        title_mod=f"Synthetic Room (size={roomsize}, T60={delay}, echoes={echos})",
        savepath=plotpath
    )
    
    plotpath_spec = f"figs/{name}_room_syn_{int(roomsize)}_{int(delay)}_{int(echos)}_spectrum.png"
    plot_comparison_spectrum(
        x, y, fs,
        title_mod=f"Synthetic Room (size={roomsize}, T60={delay}, echoes={echos})",
        savepath=plotpath_spec
    )
