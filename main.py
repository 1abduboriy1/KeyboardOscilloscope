import pygame
import numpy as np
import sounddevice as sd
import sys

# Frequency map (Middle C octave)
KEY_FREQ_MAP = {
    pygame.K_a: 261.63, # C4
    pygame.K_w: 277.18, # C#4
    pygame.K_s: 293.66, # D4
    pygame.K_e: 311.13, # D#4
    pygame.K_d: 329.63, # E4
    pygame.K_f: 349.23, # F4
    pygame.K_t: 369.99, # F#4
    pygame.K_g: 392.00, # G4
    pygame.K_y: 415.30, # G#4
    pygame.K_h: 440.00, # A4
    pygame.K_u: 466.16, # A#4
    pygame.K_j: 493.88, # B4
    pygame.K_k: 523.25  # C5
}

# Audio Settings
SAMPLE_RATE = 44100
BLOCK_SIZE = 1024

# Global variables to share data between the audio thread and the UI thread
active_keys = set()
time_counter = 0
visual_buffer = np.zeros(BLOCK_SIZE)

def audio_callback(outdata, frames, time_info, status):
    """ Generates audio data in real-time based on active keys. """
    global time_counter, visual_buffer
    
    if not active_keys:
        # If no keys are pressed, output silence and a flat line
        outdata[:] = np.zeros((frames, 1))
        visual_buffer = np.zeros(frames)
        return

    # Create a time array for the current chunk to keep the sine wave continuous
    t = (np.arange(frames) + time_counter) / SAMPLE_RATE
    wave = np.zeros(frames)
    
    # Mix the sine waves for all currently pressed keys
    for key in active_keys:
        freq = KEY_FREQ_MAP[key]
        wave += 0.1 * np.sin(2 * np.pi * freq * t) # 0.1 amplitude prevents clipping
    
    # Advance the time counter so the next chunk aligns perfectly
    time_counter += frames
    
    # Reshape for sounddevice (frames, channels) and output
    outdata[:] = wave.reshape(-1, 1)
    
    # Copy the current chunk for the Pygame oscilloscope to draw
    visual_buffer = wave.copy()

def main():
    # Initialize Pygame
    pygame.init()
    width, height = 800, 400
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("KeyboardOscilloscope 〰️")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("courier", 16)

    # Start the audio stream
    stream = sd.OutputStream(
        samplerate=SAMPLE_RATE, 
        channels=1, 
        callback=audio_callback, 
        blocksize=BLOCK_SIZE
    )
    stream.start()

    running = True
    while running:
        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in KEY_FREQ_MAP:
                    active_keys.add(event.key)
            elif event.type == pygame.KEYUP:
                if event.key in KEY_FREQ_MAP and event.key in active_keys:
                    active_keys.remove(event.key)

        # Draw Background
        screen.fill((2, 6, 23)) # Dark slate background

        # Draw Text
        text = font.render("Press A-K (white keys) and W,E,T,Y,U (black keys) to play chords.", True, (148, 163, 184))
        screen.blit(text, (20, 20))

        # Draw Oscilloscope
        points = []
        # visual_buffer values are roughly between -1.0 and 1.0 depending on how many keys are pressed
        for i, val in enumerate(visual_buffer):
            x = int((i / len(visual_buffer)) * width)
            # Scale the y value to fit nicely on the screen (leaving a 20% margin)
            y = int(height / 2 - val * (height / 2) * 0.8) 
            points.append((x, y))
            
        if len(points) > 1:
            pygame.draw.lines(screen, (56, 189, 248), False, points, 3) # Blue line

        # Update Display
        pygame.display.flip()
        clock.tick(60)

    # Cleanup
    stream.stop()
    stream.close()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()