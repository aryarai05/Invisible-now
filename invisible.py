import cv2
import mediapipe as mp
import numpy as np
import pygame
import time
import os

# --------------------- Setup ---------------------
cap = cv2.VideoCapture(0)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Initialize pygame mixer for sounds
pygame.mixer.init()
disappear_sound = os.path.join(os.getcwd(), "whoosh1.wav")  # Sound when disappearing
appear_sound = os.path.join(os.getcwd(), "whoosh2.wav")     # Sound when reappearing

def play_sound(sound_file):
    pygame.mixer.music.stop()
    pygame.mixer.music.load(sound_file)
    pygame.mixer.music.play()

# Capture background for invisibility effect
time.sleep(2)
background_frames = []
for i in range(60):
    ret, frame = cap.read()
    if ret:
        background_frames.append(np.flip(frame, axis=1))
background = np.median(background_frames, axis=0).astype(np.uint8)

# Flags
invisible = False
fade = 0  # Smooth fade effect

# --------------------- Gesture Detection ---------------------
def peace_sign_detected(hand_landmarks):
    if hand_landmarks is None:
        return False
    lm = hand_landmarks.landmark
    index_tip, middle_tip = lm[8], lm[12]
    ring_tip, pinky_tip = lm[16], lm[20]
    index_mcp, middle_mcp = lm[5], lm[9]
    ring_mcp, pinky_mcp = lm[13], lm[17]

    # Peace sign: index & middle up, others down
    if (index_tip.y < index_mcp.y and
        middle_tip.y < middle_mcp.y and
        ring_tip.y > ring_mcp.y and
        pinky_tip.y > pinky_mcp.y):
        return True
    return False

def thumbs_up_detected(hand_landmarks):
    if hand_landmarks is None:
        return False
    lm = hand_landmarks.landmark
    thumb_tip = lm[4]
    thumb_mcp = lm[2]
    index_tip, middle_tip = lm[8], lm[12]
    ring_tip, pinky_tip = lm[16], lm[20]
    index_mcp, middle_mcp = lm[5], lm[9]
    ring_mcp, pinky_mcp = lm[13], lm[17]

    # Thumbs up: thumb up, other fingers down
    if (thumb_tip.y < thumb_mcp.y and
        index_tip.y > index_mcp.y and
        middle_tip.y > middle_mcp.y and
        ring_tip.y > ring_mcp.y and
        pinky_tip.y > pinky_mcp.y):
        return True
    return False

# --------------------- Main Loop ---------------------
while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = np.flip(frame, axis=1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    result = hands.process(rgb_frame)
    hand_landmarks = result.multi_hand_landmarks[0] if result.multi_hand_landmarks else None

    # Gesture check
    if peace_sign_detected(hand_landmarks) and not invisible:
        invisible = True
        play_sound(disappear_sound)
        time.sleep(0.5)  # small delay to avoid repeated trigger

    elif thumbs_up_detected(hand_landmarks) and invisible:
        invisible = False
        play_sound(appear_sound)
        time.sleep(0.5)

    # Smooth fade
    if invisible and fade < 1.0:
        fade += 0.05
    elif not invisible and fade > 0:
        fade -= 0.05

    # Apply invisibility effect
    final_frame = cv2.addWeighted(background, fade, frame, 1-fade, 0)

    # Draw hand landmarks (optional)
    if hand_landmarks:
        mp_draw.draw_landmarks(final_frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    cv2.imshow("Magic Invisibility", final_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
