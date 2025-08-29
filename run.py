import cv2
import mediapipe as mp
import numpy as np

# Initialize mediapipe
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

# Helper function to calculate angles
def calculate_angle(a, b, c):
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360 - angle
    return angle

# Choose camera source
print("Select camera source:")
print("1: Laptop/Desktop Webcam")
print("2: Mobile IP Webcam")
cam_choice = input("Enter 1 or 2: ")

if cam_choice == '1':
    cap = cv2.VideoCapture(0)
elif cam_choice == '2':
    ip_url = input("Enter your mobile IP camera URL (e.g., http://192.168.1.20:8080/video): ")
    cap = cv2.VideoCapture(ip_url)
else:
    print("Invalid camera choice.")
    exit()

# Choose exercise
print("\nWhich exercise do you want to track?")
print("1: Push-ups")
print("2: Squats")
print("3: Stationary Lunges")
exercise = input("Enter 1, 2, or 3: ")

# Variables for counting
counter = 0
stage = None

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            print("Camera error.")
            break

        frame = cv2.flip(frame, 1)
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = pose.process(image)

        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        try:
            lm = results.pose_landmarks.landmark

            # Landmarks
            shoulder = [lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                        lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
            elbow = [lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x,
                     lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
            wrist = [lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
                     lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
            hip = [lm[mp_pose.PoseLandmark.RIGHT_HIP.value].x,
                   lm[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
            knee = [lm[mp_pose.PoseLandmark.RIGHT_KNEE.value].x,
                    lm[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]
            ankle = [lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x,
                     lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]

            feedback = ""

            if exercise == '1':  # Push-ups
                elbow_angle = calculate_angle(shoulder, elbow, wrist)
                back_angle = calculate_angle(shoulder, hip, ankle)

                if back_angle < 160:
                    feedback = "❌ Keep your back straight"
                elif elbow_angle > 160:
                    feedback = "⬆ Push-up: Up"
                    if stage == 'down':
                        stage = 'up'
                        counter += 1
                elif elbow_angle < 90:
                    feedback = "⬇ Push-up: Down"
                    if stage != 'down':
                        stage = 'down'

            elif exercise == '2':  # Squats
                knee_angle = calculate_angle(hip, knee, ankle)

                if knee_angle > 160:
                    feedback = "⬆ Stand Up"
                    if stage == 'down':
                        stage = 'up'
                        counter += 1
                elif knee_angle < 90:
                    feedback = "⬇ Squatting"
                    if stage != 'down':
                        stage = 'down'
                else:
                    feedback = "✅ Hold your squat"

            elif exercise == '3':  # Stationary Lunges
                lunge_angle = calculate_angle(hip, knee, ankle)

                if lunge_angle > 160:
                    feedback = "⬆ Lunge Up"
                    if stage == 'down':
                        stage = 'up'
                        counter += 1
                elif lunge_angle < 100:
                    feedback = "⬇ Lunging"
                    if stage != 'down':
                        stage = 'down'
                else:
                    feedback = "✅ Hold lunge position"

            # Draw feedback and counter
            cv2.putText(image, f'Count: {counter}', (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            cv2.putText(image, f'{feedback}', (20, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 0, 0), 2)

        except:
            pass

        # Draw pose landmarks
        if results.pose_landmarks:
            mp_drawing.draw_landmarks(
                image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        cv2.imshow('Exercise Counter', image)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()




####################################################################################################

#video code
# import cv2
# import mediapipe as mp
# import numpy as np
# import os

# # Initialize mediapipe
# mp_drawing = mp.solutions.drawing_utils
# mp_pose = mp.solutions.pose

# # Helper function to calculate angles
# def calculate_angle(a, b, c):
#     a = np.array(a)
#     b = np.array(b)
#     c = np.array(c)

#     radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
#     angle = np.abs(radians*180.0/np.pi)
#     if angle > 180.0:
#         angle = 360 - angle
#     return angle

# # Get video file path from user
# video_path = input("Enter the full path of your video file (e.g., C:\\Users\\YourName\\pushup.mp4): ")

# if not os.path.exists(video_path):
#     print("❌ File not found. Please check the path.")
#     exit()

# # Open video file
# cap = cv2.VideoCapture(video_path)

# # Choose exercise
# print("\nWhich exercise do you want to track?")
# print("1: Push-ups")
# print("2: Squats")
# print("3: Stationary Lunges")
# exercise = input("Enter 1, 2, or 3: ")

# # Variables for counting
# counter = 0
# stage = None

# with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
#     while cap.isOpened():
#         success, frame = cap.read()
#         if not success:
#             print("✅ Finished processing the video.")
#             break

#         frame = cv2.resize(frame, (800, 600))
#         image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         image.flags.writeable = False
#         results = pose.process(image)

#         image.flags.writeable = True
#         image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

#         try:
#             lm = results.pose_landmarks.landmark

#             shoulder = [lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
#                         lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
#             elbow = [lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x,
#                      lm[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
#             wrist = [lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
#                      lm[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
#             hip = [lm[mp_pose.PoseLandmark.RIGHT_HIP.value].x,
#                    lm[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
#             knee = [lm[mp_pose.PoseLandmark.RIGHT_KNEE.value].x,
#                     lm[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]
#             ankle = [lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x,
#                      lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]
#             heel = [lm[mp_pose.PoseLandmark.RIGHT_HEEL.value].x,
#                     lm[mp_pose.PoseLandmark.RIGHT_HEEL.value].y]

#             feedback = ""

#             if exercise == '1':  # Push-ups
#                 elbow_angle = calculate_angle(shoulder, elbow, wrist)
#                 back_angle = calculate_angle(shoulder, hip, ankle)

#                 if back_angle < 160:
#                     feedback = "❌ Keep your back straight"
#                 elif elbow_angle > 160:
#                     feedback = "⬆ Push-up: Up"
#                     if stage == 'down':
#                         stage = 'up'
#                         counter += 1
#                 elif elbow_angle < 90:
#                     feedback = "⬇ Push-up: Down"
#                     if stage != 'down':
#                         stage = 'down'

#             elif exercise == '2':  # Squats
#                 knee_angle = calculate_angle(hip, knee, ankle)

#                 if knee_angle > 160:
#                     feedback = "⬆ Stand Up"
#                     if stage == 'down':
#                         stage = 'up'
#                         counter += 1
#                 elif knee_angle < 90:
#                     feedback = "⬇ Squatting"
#                     if stage != 'down':
#                         stage = 'down'
#                 else:
#                     feedback = "✅ Hold your squat"

#             elif exercise == '3':  # Stationary Lunges
#                 lunge_angle = calculate_angle(hip, knee, ankle)

#                 if lunge_angle > 160:
#                     feedback = "⬆ Lunge Up"
#                     if stage == 'down':
#                         stage = 'up'
#                         counter += 1
#                 elif lunge_angle < 100:
#                     feedback = "⬇ Lunge Down"
#                     if stage != 'down':
#                         stage = 'down'
#                 else:
#                     feedback = "✅ Hold your lunge"

#             # Display counter and feedback
#             cv2.putText(image, f'Count: {counter}', (20, 50),
#                         cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
#             cv2.putText(image, f'{feedback}', (20, 100),
#                         cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 0, 0), 2)

#         except:
#             pass

#         mp_drawing.draw_landmarks(
#             image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

#         cv2.imshow('Exercise Counter (Press q to quit)', image)

#         if cv2.waitKey(10) & 0xFF == ord('q'):
#             break

# cap.release()
# cv2.destroyAllWindows()
