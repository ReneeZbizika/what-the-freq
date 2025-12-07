import pygame
# import sounddevice as sd
# import soundfile as sf
# from environments.room_reverb import apply_rir

pygame.init()
screen = pygame.display.set_mode((800, 600))

# Load audio
# x, fs = sf.read("voice.wav")

room_size = 5.0   # initial value

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        # Main Menu → choose an environment
        # Environment Scene → sliders appear for each preset
        # Visualization Scene → spectrogram/waveform updates

        # Simple interaction: right arrow increases room size
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT:
                room_size += 1
                print("Room size:", room_size)
                
                # y = apply_rir(x, fs, rir=generate_synthetic_rir(fs, room_size, T60=1.0))
                # sd.play(y, fs)

    screen.fill((30, 30, 30))
    pygame.display.flip()
