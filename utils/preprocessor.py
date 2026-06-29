"""
FIX 2: Preprocessing with correct ImageNet normalization for ResNet50V2.
Mean=[0.485, 0.456, 0.406], Std=[0.229, 0.224, 0.225]
"""
import cv2
import numpy as np

IMG_SIZE = 224

# FIX 2: ImageNet normalization — matches training pipeline exactly
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD  = np.array([0.229, 0.224, 0.225], dtype=np.float32)

def preprocess(face_img):
    """
    Resize and normalize face for ResNet50V2.
    Steps:
      1. Resize to 224x224
      2. Convert BGR→RGB
      3. Scale to [0,1]
      4. Normalize with ImageNet mean/std
    Returns shape (1, 224, 224, 3).
    """
    resized = cv2.resize(face_img, (IMG_SIZE, IMG_SIZE))
    # Convert BGR (OpenCV) to RGB
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    # Scale to [0, 1]
    arr = rgb.astype(np.float32) / 255.0
    # FIX 2: ImageNet normalization
    arr = (arr - IMAGENET_MEAN) / IMAGENET_STD
    return np.expand_dims(arr, axis=0)  # (1, 224, 224, 3)
