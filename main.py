"""
PHASE 7: Real-Time Deepfake Detection via Webcam
Run: python main.py
Press 'q' to quit.
"""
import cv2
import numpy as np
import tensorflow as tf
from utils.face_detector import detect_face
from utils.preprocessor import preprocess

MODEL_PATH = "model/deepfake_model.h5"
THRESHOLD = 0.5

def main():
    model = tf.keras.models.load_model(MODEL_PATH)
    print("Model loaded. Starting webcam...")

    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        face, bbox = detect_face(frame)

        if face is not None and face.size > 0:
            processed = preprocess(face)
            confidence = model.predict(processed, verbose=0)[0][0]
            label = "FAKE" if confidence > THRESHOLD else "REAL"
            color = (0, 0, 255) if label == "FAKE" else (0, 255, 0)
            score_text = f"{label} ({confidence:.2f})"

            # Draw bounding box
            x, y, w, h = bbox
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, score_text, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        else:
            cv2.putText(frame, "No face detected", (30, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

        cv2.imshow("Deepfake Detector", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
