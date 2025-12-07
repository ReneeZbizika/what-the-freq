import pygame
from game.ui.button import Button
from game.ui.dropdown import Dropdown
from game.ui.slider import Slider

from game.audio.loader import load_audio
from game.audio.player import play_audio

from dsp.preset_sys import apply_environment_preset
from environments.room import SYNTH_PRESETS
import os

def clean_rir_label(filename):
        """
        Converts filenames like:
            h190_Train_BostonTGreenline_1txts.wav
        into:
            Train Boston T Greenline
        """

        # remove extension
        name = filename.replace(".wav", "")

        # split by underscores
        parts = name.split("_")

        # remove prefix like h190
        if parts[0].startswith("h") and parts[0][1:].isdigit():
            parts = parts[1:]

        # remove suffix tokens like "1txts"
        if parts[-1].endswith("txts") or parts[-1].isdigit():
            parts = parts[:-1]

        # join with spaces
        readable = " ".join(parts)

        return readable

class SimulatorScene:
    def __init__(self, app):
        self.app = app
        self.font = pygame.font.SysFont("Courier New", 20)

        # Audio
        self.x = None
        self.fs = None
        self.y = None

        # Preset lists
        self.preset_names = ["underwater", "distance", "air_absorption",
                             "room_reverb", "synthetic_reverb"]
        
        self.audio_files = {
                            "1 Sec Guitar": "assets/audio/1sec_guitar.wav",
                            "Guitar": "assets/audio/electricguitar.wav",
                            "Flute": "assets/audio/flute.wav",
                            "Meow": "assets/audio/meow.wav",
                            "Oboe": "assets/audio/oboe.wav"
                            # percussion? speech? tambourine?
                        }
        self.audio_dropdown = Dropdown(
            340, 50, 150, 40, list(self.audio_files.keys())
        )
        
        # Cur preset
        self.current_preset = "underwater"

        self.dropdown = Dropdown(50, 50, 240, 40, self.preset_names)
        self.sliders = []   # will dynamically change for preset

        # Buttons
        self.load_btn = Button(50, 120, 160, 40, "Load Audio", self.load_audio)
        self.play_orig_btn = Button(225, 120, 200, 40, "Play Original", self.play_original)
        self.process_btn = Button(440, 120, 150, 40, "Process", self.process_audio)
        self.play_proc_btn = Button(600, 120, 160, 40, "Play Processed", self.play_processed)

        # Default sliders
        self.setup_sliders("underwater")
        
        # Status
        self.status = ""
        
        # scan /rir folder for RIR files
        self.rir_dir = "rir"
        self.rir_files = [
            f for f in os.listdir(self.rir_dir)
            if f.lower().endswith(".wav")
        ]

        # Convert filenames into readable labels
        # self.rir_labels = [os.path.splitext(f)[0] for f in self.rir_files]
        self.rir_labels = [clean_rir_label(f) for f in self.rir_files]

        # index of selected RIR
        self.selected_rir_idx = 0
        
        # synthetic rir setup
        self.synthetic_mode = "interactive"
        self.synthetic_preset_name = "Medium Marble Room"


    def setup_sliders(self, preset):
        """ Create sliders depending on which preset is selected. """
        self.sliders = []

        if preset == "underwater":
            self.sliders.append(Slider(50, 200, 300, "Depth", 0.0, 1.0, 0.5))
            self.sliders.append(Slider(50, 260, 300, "Strength", 0.5, 2.0, 1.0))

        elif preset == "distance":
            self.sliders.append(Slider(50, 200, 300, "Distance (m)", 1.0, 40.0, 10.0))

        elif preset == "air_absorption":
            self.sliders.append(Slider(50, 200, 300, "Amount", 0.0, 1.0, 0.5))

        # elif preset == "synthetic_reverb":
        #     self.sliders.append(Slider(50, 200, 300, "Room Size", 1.0, 20.0, 5.0))
        #     self.sliders.append(Slider(50, 260, 300, "T60", 0.2, 2.0, 0.8))
        elif preset == "synthetic_reverb":
            self.sliders.append(Slider(50, 200, 300, "Room L", 3.0, 30.0, 8.0))
            self.sliders.append(Slider(50, 260, 300, "Room W", 3.0, 20.0, 5.0))
            self.sliders.append(Slider(50, 320, 300, "Room H", 2.0, 12.0, 3.0))
            self.sliders.append(Slider(50, 380, 300, "Absorption", 0.05, 0.9, 0.3))
            self.sliders.append(Slider(50, 440, 300, "T60", 0.2, 3.0, 1.2))


    # def load_audio(self):
    #     # Hardcode path for now
    #     self.x, self.fs = load_audio("assets/audio/electricguitar.wav")
    #     print("Loaded audio!")
    def load_audio(self):
        choice = self.audio_dropdown.get_value()
        path = self.audio_files[choice]

        self.x, self.fs = load_audio(path)
        self.status = f"Loaded: {choice}"

    def play_original(self):
        if self.x is None:
            self.status = "No audio loaded!"
            return
        
        if self.x is not None:
            play_audio(self.x, self.fs)

    def process_audio(self):
        if self.x is None:
            self.status = "No audio loaded!"
            return

        preset = self.dropdown.get_value()

        params = {slider.name: slider.value for slider in self.sliders}
        
        if self.current_preset == "synthetic_reverb":
            params["mode"] = self.synthetic_mode
            if self.synthetic_mode == "preset":
                params["preset_name"] = self.synthetic_preset_name
        
        if preset == "room_reverb":
            filename = self.rir_files[self.selected_rir_idx]
            params["rir_path"] = os.path.join(self.rir_dir, filename)

        print("Processing:", preset, params)
        self.status = "processing..."
        pygame.display.flip()  # updates screen so the message appears
        try:
            self.y = apply_environment_preset(self.x, self.fs, preset, **params)
            self.status = "done"
        except Exception as e:
            self.status = f"error: {e}"
        # self.y = apply_environment_preset(self.x, self.fs, preset, **params)


    def play_processed(self):
        if self.y is not None:
            play_audio(self.y, self.fs)
            
    def update(self, events):
        self.dropdown.handle_events(events)
        selected = self.dropdown.get_value()

        # Only rebuild sliders when preset changes
        if selected != self.current_preset:
            self.current_preset = selected
            self.setup_sliders(selected)

        # Handle AUDIO dropdown
        self.audio_dropdown.handle_events(events)

        # Sliders
        for slider in self.sliders:
            slider.handle_events(events)

        # Buttons
        self.load_btn.handle_events(events)
        self.play_orig_btn.handle_events(events)
        self.process_btn.handle_events(events)
        self.play_proc_btn.handle_events(events)
        
        if self.current_preset == "room_reverb":
            self.handle_rir_clicks(events)
        
        if self.current_preset == "synthetic_reverb":
            self.handle_synth_preset_clicks(events)
            for ev in events:
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    self.synthetic_mode = "interactive"

    def draw(self, screen):
        screen.fill((30, 30, 30))
        
        # Text headers
        env_label = self.font.render("Select Environment", True, (200,200,200))
        screen.blit(env_label, (50, 15))
        audio_label = self.font.render("Choose Audio", True, (200,200,200))
        screen.blit(audio_label, (300, 15))

        # Sliders
        for slider in self.sliders:
            slider.draw(screen)

        # Buttons
        self.load_btn.draw(screen)
        self.play_orig_btn.draw(screen)
        self.process_btn.draw(screen)
        self.play_proc_btn.draw(screen)
        
        if self.current_preset == "room_reverb":
            self.draw_rir_selector(screen)
            
        if self.current_preset == "synthetic_reverb":
            self.draw_synth_presets(screen)

        
        # Preset dropdown
        self.dropdown.draw(screen)

        # Audio file dropdown
        self.audio_dropdown.draw(screen)

        # Status text (e.g., "Processing...", "Done!", etc.)
        status_surf = self.font.render(self.status, True, (220,220,220))
        screen.blit(status_surf, (50, 350))
        
    def draw_rir_selector(self, screen):
        start_x = 50
        start_y = 220
        gap_x = 40
        gap_y = 35
        max_width = self.app.width - 50   # screen width minus margins

        mouse_pos = pygame.mouse.get_pos()

        x = start_x
        y = start_y

        for i, label in enumerate(self.rir_labels):
            text_surface = self.font.render(label, True, (255,255,255))
            text_width = text_surface.get_width()

            # if label would exceed screen width → wrap to next line
            if x + text_width > max_width:
                x = start_x
                y += gap_y

            # detect hover
            rect = pygame.Rect(x, y, text_width, text_surface.get_height())
            is_hover = rect.collidepoint(mouse_pos)
            is_selected = (i == self.selected_rir_idx)

            # determine color
            if is_selected:
                color = (255, 230, 0)     # selected: bright yellow
            elif is_hover:
                color = (255, 200, 0)     # hover: dimmer yellow
            else:
                color = (230, 230, 230)   # normal white

            # render label with color
            text_surface = self.font.render(label, True, color)
            screen.blit(text_surface, (x, y))

            # underline selected
            if is_selected:
                pygame.draw.line(
                    screen,
                    color,
                    (x, y + text_surface.get_height()),
                    (x + text_width, y + text_surface.get_height()),
                    2,
                )

            # store clickable regions for use in click handler
            # (optional, if you want to decouple logic)
            x += text_width + gap_x

   
    def handle_rir_clicks(self, events):
        start_x = 50
        start_y = 220
        gap_x = 40
        gap_y = 35
        max_width = self.app.width - 50

        x = start_x
        y = start_y

        for i, label in enumerate(self.rir_labels):
            w = self.font.size(label)[0]
            h = self.font.size(label)[1]

            # wrap text to next line if needed
            if x + w > max_width:
                x = start_x
                y += gap_y

            rect = pygame.Rect(x, y, w, h)

            for ev in events:
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    if rect.collidepoint(ev.pos):
                        self.selected_rir_idx = i
                        self.status = f"Selected RIR: {label}"

            x += w + gap_x


    
    def draw_synth_presets(self, screen):
        labels = list(SYNTH_PRESETS.keys())

        start_x = 50
        start_y = 500
        gap_x = 40
        gap_y = 35
        max_width = self.app.width - 50
        mouse = pygame.mouse.get_pos()

        x = start_x
        y = start_y

        for name in labels:
            color = (230,230,230)  # default

            # wrap
            text_w = self.font.size(name)[0]
            if x + text_w > max_width:
                x = start_x
                y += gap_y

            # hover/selected
            rect = pygame.Rect(x, y, text_w, self.font.get_height())
            if rect.collidepoint(mouse):
                color = (255,200,0)
            if name == self.synthetic_preset_name:
                color = (255,230,0)

            # draw
            surf = self.font.render(name, True, color)
            screen.blit(surf, (x, y))

            # underline selected
            if name == self.synthetic_preset_name:
                pygame.draw.line(screen, color,
                                (x, y+surf.get_height()),
                                (x+text_w, y+surf.get_height()), 2)

            x += text_w + gap_x
        
    def handle_synth_preset_clicks(self, events):
        from environments.room import SYNTH_PRESETS
        labels = list(SYNTH_PRESETS.keys())

        start_x = 50
        start_y = 500
        gap_x = 40
        gap_y = 35
        max_width = self.app.width - 50

        x = start_x
        y = start_y

        for name in labels:
            w = self.font.size(name)[0]
            h = self.font.get_height()

            if x + w > max_width:
                x = start_x
                y += gap_y

            rect = pygame.Rect(x, y, w, h)

            for ev in events:
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    if rect.collidepoint(ev.pos):
                        self.synthetic_mode = "preset"
                        self.synthetic_preset_name = name
                        self.status = f"Preset selected: {name}"

            x += w + gap_x
