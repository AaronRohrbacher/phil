from gpiozero import Button
from signal import pause
from pydub import AudioSegment
import pygame
import threading
import time

audio_file_path = "in_the_air_tonight.wav"
duration_seconds = 10  # e.g. play 5 seconds then fadeout
button_gpio = 21
start_seconds = 221.158

audio = AudioSegment.from_file(audio_file_path)
start_ms = int(start_seconds * 1000)
trimmed_audio = audio[start_ms:]
adjusted_audio_file_path = "adjusted_audio.wav"
trimmed_audio.export(adjusted_audio_file_path, format="wav")

pygame.mixer.init()
pygame.mixer.music.load(adjusted_audio_file_path)

button = Button(button_gpio, pull_up=True, bounce_time=0.05)

def play_clip():
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
    print("Playing clip...")
    pygame.mixer.music.play()

    def stop_after_delay():
        if duration_seconds > 0:
            time.sleep(duration_seconds)
            pygame.mixer.music.fadeout(3000)
            print("Fading out after delay.")

    threading.Thread(target=stop_after_delay, daemon=True).start()

button.when_pressed = play_clip

print("Ready. Press the button.")
pause()
