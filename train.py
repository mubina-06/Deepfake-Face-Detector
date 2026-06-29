"""
Deepfake Detection — Fixed Training Script (All 5 Issues Addressed)
FIX 1: Class labels verified — 0=real, 1=fake (correct)
FIX 2: ImageNet normalization mean/std applied correctly
FIX 3: Confusion matrix + classification report added
FIX 4: Class weights applied for imbalance
FIX 5: Unfreeze top layers for better fine-tuning
Run: py -3.12 train.py --real <path> --fake <path>
"""
import os, argparse, numpy as np, cv2
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
from sklearn.metrics import confusion_matrix, classification_report
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import ResNet50V2
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau

IMG_SIZE   = 224
MODEL_PATH = "model/deepfake_model.h5"

# ── FIX 2: ImageNet normalization constants ───────────────────────────────────
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD  = np.array([0.229, 0.224, 0.225], dtype=np.float32)

def normalize_imagenet(img):
    """Normalize with ImageNet mean and std — matches ResNet expected input."""
    img = img / 255.0                        # scale to [0, 1]
    img = (img - IMAGENET_MEAN) / IMAGENET_STD  # normalize
    return img.astype(np.float32)

def load_data(real_dir, fake_dir):
    X, y = [], []
    # FIX 1: Verified — label 0=REAL, label 1=FAKE
    for label, folder in enumerate([real_dir, fake_dir]):
        if not os.path.exists(folder):
            print(f"Warning: {folder} not found"); continue
        files = [f for f in os.listdir(folder)
                 if f.lower().endswith(('.jpg','.jpeg','.png'))]
        name = 'REAL (0)' if label == 0 else 'FAKE (1)'
        print(f"Loading {name} — {len(files)} images from {folder}")
        for fname in files:
            img = cv2.imread(os.path.join(folder, fname))
            if img is None: continue
            img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            X.append(img)
            y.append(label)
    return np.array(X, dtype=np.float32), np.array(y, dtype=np.float32)

def augment(img, lbl):
    img = tf.image.random_flip_left_right(img)
    img = tf.image.random_brightness(img, 0.2)
    img = tf.image.random_contrast(img, 0.8, 1.2)
    img = tf.image.random_saturation(img, 0.8, 1.2)
    img = tf.image.random_hue(img, 0.05)
    img = tf.image.random_crop(img, [IMG_SIZE-16, IMG_SIZE-16, 3])
    img = tf.image.resize(img, [IMG_SIZE, IMG_SIZE])
    img = tf.clip_by_value(img, 0, 255)
    return img, lbl

def make_ds(X, y, batch, aug=False):
    # Apply ImageNet normalization
    X_norm = np.array([normalize_imagenet(img) for img in X])
    ds = tf.data.Dataset.from_tensor_slices((X_norm, y))
    if aug:
        # Augment on raw then normalize
        raw_ds = tf.data.Dataset.from_tensor_slices((X, y))
        raw_ds = raw_ds.shuffle(len(X), reshuffle_each_iteration=True)
        raw_ds = raw_ds.map(augment, num_parallel_calls=tf.data.AUTOTUNE)
        raw_ds = raw_ds.map(
            lambda x, y: (tf.numpy_function(
                lambda img: normalize_imagenet(img.numpy()),
                [x], tf.float32), y),
            num_parallel_calls=tf.data.AUTOTUNE)
        return raw_ds.batch(batch).prefetch(tf.data.AUTOTUNE)
    return ds.batch(batch).prefetch(tf.data.AUTOTUNE)

def build_model():
    # FIX 5: Unfreeze last 2 blocks (layer3, layer4 equivalent in ResNet50V2)
    base = ResNet50V2(
        include_top=False,
        weights="imagenet",
        input_shape=(IMG_SIZE, IMG_SIZE, 3)
    )
    # Freeze all first
    base.trainable = False

    inp = layers.Input(shape=(IMG_SIZE, IMG_SIZE, 3))
    x   = base(inp, training=False)
    x   = layers.GlobalAveragePooling2D()(x)
    x   = layers.BatchNormalization()(x)
    x   = layers.Dense(512, activation="relu",
                       kernel_regularizer=tf.keras.regularizers.l2(1e-4))(x)
    x   = layers.Dropout(0.5)(x)
    x   = layers.Dense(128, activation="relu")(x)
    x   = layers.Dropout(0.3)(x)
    out = layers.Dense(1, activation="sigmoid")(x)

    return models.Model(inp, out), base

def unfreeze_top_layers(base, n=80):
    """FIX 5: Unfreeze top n layers for fine-tuning."""
    base.trainable = True
    for layer in base.layers[:-n]:
        layer.trainable = False
    trainable = sum(1 for l in base.layers if l.trainable)
    print(f"Unfrozen {trainable} layers in ResNet50V2 base")

def evaluate_model(model, X_val, y_val, batch):
    """FIX 3: Confusion matrix + classification report."""
    X_norm = np.array([normalize_imagenet(img) for img in X_val])
    preds  = model.predict(X_norm, batch_size=batch, verbose=0)
    y_pred = (preds[:, 0] > 0.5).astype(int)

    print("\n" + "="*50)
    print("CONFUSION MATRIX")
    print("="*50)
    cm = confusion_matrix(y_val, y_pred)
    print(f"              Predicted")
    print(f"              REAL  FAKE")
    print(f"Actual REAL   {cm[0][0]:4d}  {cm[0][1]:4d}")
    print(f"Actual FAKE   {cm[1][0]:4d}  {cm[1][1]:4d}")

    print("\n" + "="*50)
    print("CLASSIFICATION REPORT")
    print("="*50)
    print(classification_report(y_val, y_pred,
                                target_names=['REAL', 'FAKE']))

    # Per-class accuracy
    real_acc = cm[0][0] / (cm[0][0] + cm[0][1]) * 100 if cm[0].sum() > 0 else 0
    fake_acc = cm[1][1] / (cm[1][0] + cm[1][1]) * 100 if cm[1].sum() > 0 else 0
    print(f"REAL detection accuracy: {real_acc:.1f}%")
    print(f"FAKE detection accuracy: {fake_acc:.1f}%")
    print("="*50)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real",   default="frames/real")
    parser.add_argument("--fake",   default="frames/fake")
    parser.add_argument("--epochs", type=int, default=25)
    parser.add_argument("--batch",  type=int, default=16)
    args = parser.parse_args()

    print("Loading data...")
    X, y = load_data(args.real, args.fake)
    if len(X) == 0:
        print("No images found."); exit(1)

    real_count = int((y == 0).sum())
    fake_count = int((y == 1).sum())
    print(f"\nDataset: {len(X)} total | REAL(0): {real_count} | FAKE(1): {fake_count}")

    # FIX 4: Class weights for imbalance
    cw = compute_class_weight('balanced', classes=np.array([0, 1]), y=y)
    class_weights = {0: float(cw[0]), 1: float(cw[1])}
    print(f"Class weights — REAL: {class_weights[0]:.3f}, FAKE: {class_weights[1]:.3f}")
    if abs(class_weights[0] - class_weights[1]) > 0.1:
        print("⚠ Class imbalance detected — applying class weights to loss function")

    X_tr, X_val, y_tr, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)

    print(f"Train: {len(X_tr)} | Val: {len(X_val)}")

    tr_ds  = make_ds(X_tr,  y_tr,  args.batch, aug=True)
    val_ds = make_ds(X_val, y_val, args.batch, aug=False)

    model, base = build_model()
    model.summary()

    cbs = [
        ModelCheckpoint(MODEL_PATH, save_best_only=True,
                        monitor="val_accuracy", verbose=1),
        EarlyStopping(patience=6, restore_best_weights=True, verbose=1),
        ReduceLROnPlateau(patience=3, factor=0.4, min_lr=1e-7, verbose=1),
    ]

    # Phase 1 — frozen base
    print("\n=== Phase 1: Training head (ResNet50V2 frozen) ===")
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3),
                  loss="binary_crossentropy", metrics=["accuracy"])
    model.fit(tr_ds, validation_data=val_ds, epochs=args.epochs,
              class_weight=class_weights, callbacks=cbs)

    # FIX 5: Phase 2 — unfreeze top 80 layers
    print("\n=== Phase 2: Fine-tuning top 80 layers ===")
    unfreeze_top_layers(base, n=80)
    model.compile(optimizer=tf.keras.optimizers.Adam(5e-6),
                  loss="binary_crossentropy", metrics=["accuracy"])
    model.fit(tr_ds, validation_data=val_ds, epochs=args.epochs,
              class_weight=class_weights, callbacks=cbs)

    model.save(MODEL_PATH)
    print(f"\nModel saved → {MODEL_PATH}")

    # FIX 3: Final evaluation with confusion matrix
    print("\nRunning final evaluation...")
    evaluate_model(model, X_val, y_val, args.batch)
