import numpy as np
import soundfile as sf

# Underwater
from environments.underwater import simulate_underwater

#Distance
from environments.distance import simulate_distance

# Air Absorption
from environments.air import simulate_air_absorption

# Real RIR + synthetic RIR
from environments.room import (
    apply_rir,
    generate_synthetic_rir,
    fft_convolve,
)
from environments.room import generate_synthetic_rir_updated, fft_convolve, SYNTH_PRESETS

def apply_environment_preset(x, fs, preset, **params):
    """
    Central routing function for the GUI.
    Calls the correct DSP function based on the preset name.
    """

    # -------------------------
    # UNDERWATER
    # -------------------------
    if preset == "underwater":
        depth = params.get("Depth", 0.5)
        strength = params.get("Strength", 1.0)
        return simulate_underwater(x, fs, depth=depth, strength=strength)

    # -------------------------
    # DISTANCE (simple version)
    # -------------------------
    elif preset == "distance":
        dist = params.get("Distance (m)", 10.0)
        # Simple attenuation + HF filtering
        gain = 1.0 / max(1.0, dist)
        # Very naive high-frequency loss
        lowpass_cutoff = 8000 / (1 + 0.05 * dist)
        from filters.filter_design import design_lowpass
        from filters.apply_filter import apply_frequency_filter

        N_fft = len(x)
        H = design_lowpass(fs, lowpass_cutoff, N_fft, rolloff_hz=2000)
        y = apply_frequency_filter(x, fs, H)
        return gain * y

    # -------------------------
    # AIR ABSORPTION
    # -------------------------
    elif preset == "air_absorption":
        amt = params.get("Amount", 0.5)

        # Simple HF roll-off model (just a lowpass)
        cutoff = 12000 * (1 - amt) + 2000
        from filters.filter_design import design_lowpass
        from filters.apply_filter import apply_frequency_filter

        N_fft = len(x)
        H = design_lowpass(fs, cutoff_hz=cutoff, N_fft=N_fft, rolloff_hz=3000)
        return apply_frequency_filter(x, fs, H)

    # -------------------------
    # ROOM REVERB USING REAL RIR
    # -------------------------
    elif preset == "room_reverb":
        rir_path = params.get("rir_path")
        if rir_path is None:
            raise ValueError("room_reverb requires 'rir_path' argument")

        rir, fs_rir = sf.read(rir_path)

        # resample RIR if necessary
        if fs_rir != fs:
            import librosa
            rir = librosa.resample(
                rir.astype(float), orig_sr=fs_rir, target_sr=fs
            ).astype(np.float32)

        return apply_rir(x, fs, rir=rir)

    # -------------------------
    # SYNTHETIC REVERB
    # -------------------------
    

    elif preset == "synthetic_reverb":
        mode = params.get("mode", "interactive")  # "interactive" or "preset"

        if mode == "preset":
            preset_name = params.get("preset_name", "Medium Marble Room")
            cfg = SYNTH_PRESETS[preset_name]
            rir = generate_synthetic_rir_updated(fs, **cfg)

        else:  # interactive mode (from sliders)
            # e.g. sliders: Room L, Room W, Room H, Absorption, T60
            L = params.get("Room L", 8.0)
            W = params.get("Room W", 5.0)
            H = params.get("Room H", 3.0)
            absorption = params.get("Absorption", 0.3)
            T60_slider = params.get("T60", 1.2)

            rir = generate_synthetic_rir_updated(
                fs,
                room_dims=(L, W, H),
                early_reflections=4,
                absorption=absorption,
                T60_manual=T60_slider,
                T60_method="auto",
            )

        return fft_convolve(x, rir)

    # elif preset == "synthetic_reverb":
    #     room_size = params.get("Room Size", 5.0)
    #     T60 = params.get("T60", 0.8)
    #     echos = 4  # default to match `generate_synthetic_rir`

    #     rir_syn = generate_synthetic_rir(
    #         fs, room_size=room_size, T60=T60, early_reflections=echos
    #     )
    #     return fft_convolve(x, rir_syn)

    else:
        raise ValueError(f"Unknown preset '{preset}'")
