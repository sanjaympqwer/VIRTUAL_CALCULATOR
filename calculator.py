import cv2
import mediapipe as mp
import math

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

buttons = [
    ["7", "8", "9", "/"],
    ["4", "5", "6", "*"],
    ["1", "2", "3", "-"],
    ["C", "0", "=", "+"]
]

expression = ""
btn_w, btn_h = 45, 45

pinch_active = False  # Flag to track pinch state

def draw_buttons(img):
    for y, row in enumerate(buttons):
        for x, btn in enumerate(row):
            x_pos = x * (btn_w + 5) + 50
            y_pos = y * (btn_h + 5) + 150
            cv2.rectangle(img, (x_pos, y_pos), (x_pos+btn_w, y_pos+btn_h), (200, 200, 200), -1)
            cv2.putText(img, btn, (x_pos+12, y_pos+30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (50, 50, 50), 2)
    return img

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    draw_buttons(frame)
    cv2.rectangle(frame, (50, 50), (300, 100), (255, 255, 255), -1)
    cv2.putText(frame, expression, (60, 85), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)
            h, w, _ = frame.shape

            # Get fingertips
            index_tip = handLms.landmark[8]
            thumb_tip = handLms.landmark[4]
            cx_index, cy_index = int(index_tip.x * w), int(index_tip.y * h)
            cx_thumb, cy_thumb = int(thumb_tip.x * w), int(thumb_tip.y * h)

            cv2.circle(frame, (cx_index, cy_index), 8, (0, 255, 0), -1)
            cv2.circle(frame, (cx_thumb, cy_thumb), 8, (255, 0, 0), -1)

            # Distance for pinch detection
            distance = math.hypot(cx_thumb - cx_index, cy_thumb - cy_index)

            if distance < 30:  # Pinch detected
                if not pinch_active:  # Only trigger on new pinch
                    for y, row in enumerate(buttons):
                        for x, btn in enumerate(row):
                            x_pos = x * (btn_w + 5) + 50
                            y_pos = y * (btn_h + 5) + 150
                            if x_pos < cx_index < x_pos+btn_w and y_pos < cy_index < y_pos+btn_h:
                                if btn == "C":
                                    expression = ""
                                elif btn == "=":
                                    try:
                                        expression = str(eval(expression))
                                    except:
                                        expression = "Error"
                                else:
                                    expression += btn
                    pinch_active = True
            else:
                pinch_active = False  # Reset when fingers separate

    cv2.imshow("Virtual Calculator", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()


cv2.namedWindow("Virtual Calculator", cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty("Virtual Calculator", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
