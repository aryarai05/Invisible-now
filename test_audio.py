import pygame
import os

# Initialize pygame mixer
pygame.mixer.init()

# Paths to your WAV files
disappear_sound = os.path.join(os.getcwd(), "whoosh1.wav")
appear_sound = os.path.join(os.getcwd(), "whoosh2.wav")

# Play disappear sound
print("Playing disappear sound...")
pygame.mixer.music.load(disappear_sound)
pygame.mixer.music.play()
input("Press Enter to play next sound...")

# Play appear sound
print("Playing appear sound...")
pygame.mixer.music.load(appear_sound)
pygame.mixer.music.play()
input("Press Enter to stop")
