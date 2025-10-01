import cv2
import mediapipe as mp
import numpy as np
import time
import math

# Setup
stroke_points = {'Left': [], 'Right': []}
mp_drawing = mp.solutions.drawing_utils
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

cap = cv2.VideoCapture(0)
canvas = np.zeros((480, 640, 3), dtype=np.uint8)
drawing_states = {'Left': False, 'Right': False}
prev_points = {'Left': None, 'Right': None}
colors = [(255, 0, 255), (0, 255, 0), (0, 0, 255), (255, 255, 255)]
color_index = 0

def detect_gesture(landmarks):
    thumb_tip = landmarks[4]
    index_tip = landmarks[8]
    distance = math.hypot(index_tip.x - thumb_tip.x, index_tip.y - thumb_tip.y)

    fingers_folded = sum(
        1 for tip_id in [8, 12, 16, 20] if landmarks[tip_id].y > landmarks[tip_id - 2].y)

    middle_extended = landmarks[12].y < landmarks[10].y
    ring_extended = landmarks[16].y < landmarks[14].y
    pinky_extended = landmarks[20].y < landmarks[18].y

    if distance < 0.05 and middle_extended and ring_extended and pinky_extended:
        return 'ok'
    elif distance < 0.05:
        return 'pinch'
    elif fingers_folded == 4:
        return 'fist'
    return 'none'

def draw_color_bar(img):
    bar_height = 40
    for i, color in enumerate(colors):
        x1, x2 = i * 160, (i + 1) * 160
        cv2.rectangle(img, (x1, 0), (x2, bar_height), color, -1)
        if i == color_index:
            cv2.rectangle(img, (x1, 0), (x2, bar_height), (0, 0, 0), 2)

while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for idx, (hand_landmarks, handedness) in enumerate(zip(results.multi_hand_landmarks, results.multi_handedness)):
            hand_label = handedness.classification[0].label  # 'Left' or 'Right'

            # Bounding Box
            x_vals = [lm.x for lm in hand_landmarks.landmark]
            y_vals = [lm.y for lm in hand_landmarks.landmark]
            x_min, x_max = int(min(x_vals) * w), int(max(x_vals) * w)
            y_min, y_max = int(min(y_vals) * h), int(max(y_vals) * h)
            cv2.rectangle(frame, (x_min-10, y_min-10), (x_max+10, y_max+10), (0, 255, 255), 2)

            # Gesture & Landmarks
            gesture = detect_gesture(hand_landmarks.landmark)
            cv2.putText(frame, f"{hand_label} - {gesture}", (x_min, y_min - 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Index fingertip for drawing
            index_tip = hand_landmarks.landmark[8]
            cx, cy = int(index_tip.x * w), int(index_tip.y * h)

            # GUI Color Picker (Right Hand only)
            if hand_label == 'Right' and cy < 40:
                color_index = cx // 160 if cx < 640 else color_index
                time.sleep(0.3)  # Prevent accidental switches

            # Gesture Actions per Hand
            if hand_label == 'Left':
                if gesture == 'pinch':
                    if prev_points[hand_label] is not None:
                        prev_x, prev_y = prev_points[hand_label]
                        cv2.line(canvas, (prev_x, prev_y), (cx, cy), colors[color_index], 5)
                prev_points[hand_label] = (cx, cy)
                stroke_points[hand_label].append((cx, cy))
                drawing_states[hand_label] = True
            elif gesture == 'fist':
                drawing_states[hand_label] = False
                prev_points[hand_label] = None

                if len(stroke_points[hand_label]) > 5:
                    pts = np.array(stroke_points[hand_label])
                    # Try to fit a line
                    [vx, vy, x0, y0] = cv2.fitLine(pts, cv2.DIST_L2, 0, 0.01, 0.01)
                    line_fit = True

                    # Try to fit a circle
                    (x_circ, y_circ), radius = cv2.minEnclosingCircle(pts)
                    distances = [cv2.norm((x - x_circ, y - y_circ)) for x, y in pts]
                    avg_dist = np.mean(distances)
                    deviation = np.std(distances)

                    if deviation < 10:
                        # Draw perfect circle
                        cv2.circle(canvas, (int(x_circ), int(y_circ)), int(radius), colors[color_index], 3)
                        print("⭕ AI drew a circle")
                    elif len(pts) >= 2:
                        pt1 = (pts[0][0], pts[0][1])
                        pt2 = (pts[-1][0], pts[-1][1])
                        cv2.line(canvas, pt1, pt2, colors[color_index], 3)
                        print("📏 AI drew a straight line")

                stroke_points[hand_label] = []
            elif gesture == 'ok':
                canvas[:] = 0
                stroke_points[hand_label] = []
                print("🧼 Canvas cleared")
                time.sleep(0.3)
            elif hand_label == 'Right':
                if gesture == 'pinch':
                    color_index = (color_index + 1) % len(colors)
                    time.sleep(0.3)
                elif gesture == 'ok':
                    filename = f"drawing_{int(time.time())}.png"
                    cv2.imwrite(filename, canvas)
                    print(f"✅ Saved drawing as {filename}")
                    time.sleep(0.3)
                elif gesture == 'fist':
                    prev_points[hand_label] = None

    # Merge canvas & display
    draw_color_bar(frame)
    output = cv2.addWeighted(frame, 1, canvas, 1, 0)

    cv2.putText(output, "L: Draw/Clear | R: Color/Save | Q: Quit", (10, 470),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)

    cv2.imshow("Creative Air Drawing (Dual Hand Gestures)", output)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
