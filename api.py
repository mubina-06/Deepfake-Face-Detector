"""
FastAPI backend — Deepfake Detector API
Run: uvicorn api:app --reload --port 8000
"""
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import cv2, numpy as np, tempfile, time, os, base64, tensorflow as tf
from utils.face_detector import detect_face
from utils.preprocessor import preprocess
from utils.gradcam import get_gradcam_heatmap, overlay_heatmap

app = FastAPI(title="Deepfake Detector API", version="2.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_PATH = "model/deepfake_model.h5"
THRESHOLD  = 0.4
model      = None

@app.on_event("startup")
def load():
    global model
    if not os.path.exists(MODEL_PATH):
        print(f"WARNING: Model not found at {MODEL_PATH}. Run train.py first.")
        return
    model = tf.keras.models.load_model(MODEL_PATH)
    print("Model loaded successfully.")

def to_b64(frame_rgb):
    _, buf = cv2.imencode(".jpg", cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR),
                          [cv2.IMWRITE_JPEG_QUALITY, 85])
    return base64.b64encode(buf).decode()

def run_predict(frame):
    if model is None:
        return None
    t0 = time.time()
    face, bbox = detect_face(frame)
    if face is None or face.size == 0:
        return None
    processed = preprocess(face)
    
    # Run multiple predictions with slight variations for stability
    preds = []
    preds.append(float(model.predict(processed, verbose=0)[0][0]))
    
    # Flip horizontally and predict again
    flipped = preprocess(cv2.flip(face, 1))
    preds.append(float(model.predict(flipped, verbose=0)[0][0]))
    
    # Average predictions for more stable result
    conf  = float(np.mean(preds))
    label = "FAKE" if conf > THRESHOLD else "REAL"
    elapsed = round(time.time() - t0, 3)

    # Annotated image
    ann = frame.copy()
    color = (80, 80, 255) if label == "FAKE" else (80, 220, 80)
    x, y, w, h = bbox
    cv2.rectangle(ann, (x,y), (x+w,y+h), color, 2)
    cv2.putText(ann, f"{label} {conf:.0%}", (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX, .7, color, 2)
    ann_rgb = cv2.cvtColor(ann, cv2.COLOR_BGR2RGB)

    # Grad-CAM (optional — skip if it fails)
    hm_b64 = ov_b64 = None
    try:
        hm     = get_gradcam_heatmap(model, processed)
        hm_r   = cv2.resize(hm, (face.shape[1], face.shape[0]))
        hm_c   = cv2.applyColorMap(np.uint8(255*hm_r), cv2.COLORMAP_JET)
        hm_rgb = cv2.cvtColor(hm_c, cv2.COLOR_BGR2RGB)
        hm_b64 = to_b64(hm_rgb)
        ov     = overlay_heatmap(hm, face)
        ov_rgb = cv2.cvtColor(ov, cv2.COLOR_BGR2RGB)
        ov_b64 = to_b64(ov_rgb)
    except Exception as e:
        print(f"Grad-CAM skipped: {e}")

    return {
        "label":           label,
        "confidence":      round(conf, 4),
        "real_prob":       round((1 - conf) * 100, 2),
        "fake_prob":       round(conf * 100, 2),
        "processing_time": elapsed,
        "annotated":       to_b64(ann_rgb),
        "original":        to_b64(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)),
        "heatmap":         hm_b64,
        "overlay":         ov_b64,
    }

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None, "version": "2.1.0"}

@app.post("/predict/webcam")
async def predict_webcam(file: UploadFile = File(...)):
    """Accepts a single webcam frame (JPEG) and returns prediction."""
    if model is None:
        raise HTTPException(503, "Model not loaded.")
    data  = await file.read()
    arr   = np.frombuffer(data, np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(400, "Invalid frame.")
    result = run_predict(frame)
    if result is None:
        return JSONResponse({"error": "No face detected"}, status_code=422)
    return result

@app.post("/predict/image")
async def predict_image(file: UploadFile = File(...)):
    if model is None:
        raise HTTPException(503, "Model not loaded. Run train.py first.")
    data  = await file.read()
    arr   = np.frombuffer(data, np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(400, "Invalid image file.")
    result = run_predict(frame)
    if result is None:
        return JSONResponse({"error": "No face detected in the image."}, status_code=422)
    return result

@app.post("/predict/video")
async def predict_video(file: UploadFile = File(...)):
    if model is None:
        raise HTTPException(503, "Model not loaded. Run train.py first.")
    data  = await file.read()
    tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tfile.write(data); tfile.close()

    cap   = cv2.VideoCapture(tfile.name)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    fake_c = real_c = frame_n = 0
    first_result = None
    t0 = time.time()

    while True:
        ret, frame = cap.read()
        if not ret: break
        if frame_n % 10 == 0:
            r = run_predict(frame)
            if r:
                if r["label"] == "FAKE": fake_c += 1
                else: real_c += 1
                if first_result is None: first_result = r
        frame_n += 1

    cap.release()
    try: os.unlink(tfile.name)
    except: pass

    if fake_c + real_c == 0:
        return JSONResponse({"error": "No faces detected in the video."}, status_code=422)

    total_det = fake_c + real_c
    verdict   = "FAKE" if fake_c > real_c else "REAL"
    pf = fake_c / total_det * 100
    pr = 100 - pf

    return {
        "label":           verdict,
        "confidence":      round(pr/100 if verdict=="REAL" else pf/100, 4),
        "real_prob":       round(pr, 2),
        "fake_prob":       round(pf, 2),
        "processing_time": round(time.time() - t0, 2),
        "frames_analyzed": total_det,
        "annotated":       first_result["annotated"] if first_result else None,
        "original":        first_result["original"]  if first_result else None,
        "heatmap":         first_result["heatmap"]   if first_result else None,
        "overlay":         first_result["overlay"]   if first_result else None,
    }
