"""
Grad-CAM explainability — auto-detects last conv layer.
"""
import numpy as np
import cv2
import tensorflow as tf

def get_last_conv_layer(model):
    """Find the last Conv2D layer name automatically."""
    for layer in reversed(model.layers):
        if isinstance(layer, tf.keras.layers.Conv2D):
            return layer.name
        # Handle nested models (e.g. EfficientNetB0 inside Sequential/Functional)
        if hasattr(layer, 'layers'):
            for sub in reversed(layer.layers):
                if isinstance(sub, tf.keras.layers.Conv2D):
                    return sub.name
    return None

def get_gradcam_heatmap(model, img_array):
    """
    Generates a Grad-CAM heatmap for the given image.
    img_array: shape (1, 224, 224, 3)
    """
    # Find the inner EfficientNet base model
    base_model = None
    for layer in model.layers:
        if hasattr(layer, 'layers') and len(layer.layers) > 10:
            base_model = layer
            break

    if base_model is None:
        raise ValueError("Could not find base model for Grad-CAM")

    # Get last conv layer from base
    last_conv = None
    for layer in reversed(base_model.layers):
        if isinstance(layer, tf.keras.layers.Conv2D):
            last_conv = layer.name
            break

    if last_conv is None:
        raise ValueError("No Conv2D layer found")

    # Build grad model using base model's layers
    grad_model = tf.keras.models.Model(
        inputs=model.inputs,
        outputs=[base_model.get_layer(last_conv).output, model.output]
    )

    with tf.GradientTape() as tape:
        conv_outputs, predictions = grad_model(img_array)
        loss = predictions[:, 0]

    grads = tape.gradient(loss, conv_outputs)
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
    conv_outputs = conv_outputs[0]
    heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap).numpy()
    heatmap = np.maximum(heatmap, 0) / (heatmap.max() + 1e-8)
    return heatmap

def overlay_heatmap(heatmap, original_face, alpha=0.4):
    heatmap_resized = cv2.resize(heatmap, (original_face.shape[1], original_face.shape[0]))
    heatmap_colored = cv2.applyColorMap(np.uint8(255 * heatmap_resized), cv2.COLORMAP_JET)
    overlaid = cv2.addWeighted(original_face, 1 - alpha, heatmap_colored, alpha, 0)
    return overlaid
