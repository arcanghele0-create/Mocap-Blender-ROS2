import cv2
import mediapipe as mp

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

pose = mp_pose.Pose(
    model_complexity=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

camara = cv2.VideoCapture(0)

if not camara.isOpened():
    print("No se pudo abrir la camara.")
    pose.close()
    exit()

camara.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camara.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

while camara.isOpened():

    correcto, imagen = camara.read()

    if not correcto:
        break

    rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)

    resultado = pose.process(rgb)

    if resultado.pose_landmarks:

        mp_drawing.draw_landmarks(
            imagen,
            resultado.pose_landmarks,
            mp_pose.POSE_CONNECTIONS
        )

        cantidad = len(resultado.pose_landmarks.landmark)

        cv2.putText(
            imagen,
            f"Landmarks: {cantidad}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

    cv2.imshow("Captura de movimiento corporal", imagen)

    if cv2.waitKey(1) & 0xFF == 27:
        break

camara.release()
pose.close()
cv2.destroyAllWindows()
