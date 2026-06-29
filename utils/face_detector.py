"""
PHASE 4: Face detection using MTCNN.
Returns cropped face region from an image/frame.
"""
import cv2
import numpy as np
from mtcnn import MTCNN

detector = MTCNN()

def detect_face(frame):
    """
    Detects the largest face in a frame.
    Returns (cropped_face, bounding_box) or (None, None) if no face found.
    """
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = detector.detect_faces(rgb)

    if not results:
        return None, None

    # Pick the face with highest confidence
    best = max(results, key=lambda x: x['confidence'])
    x, y, w, h = best['box']

    # Clamp to frame bounds
    x, y = max(0, x), max(0, y)
    face = frame[y:y+h, x:x+w]

    return face, (x, y, w, h)
