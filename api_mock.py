"""
Mock FastAPI backend for Deepfake Detector (when TensorFlow is not available)
Run: uvicorn api_mock:app --reload --port 8000
"""
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import cv2, numpy as np, tempfile, time, os, base64, random

app = FastAPI(title="Deepfake Detector API (Mock)", version="2.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def to_b64(frame_rgb):
    _, buf = cv2.imencode(".jpg", cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR),
                          [cv2.IMWRITE_JPEG_QUALITY, 85])
    return base64.b64encode(buf).decode()

def mock_predict(frame):
    """Mock prediction function that randomly assigns REAL or FAKE"""
    t0 = time.time()
    
    # Simulate face detection
    height, width = frame.shape[:2]
    
    # Mock face detection - create a bounding box in the center
    face_size = min(width, height) // 3
    x = (width - face_size) // 2
    y = (height - face_size) // 2
    w = h = face_size
    bbox = (x, y, w, h)
    
    # Generate random prediction
    conf = random.uniform(0.1, 0.9)
    label = "FAKE" if conf > 0.5 else "REAL"
    elapsed = round(time.time() - t0, 3)

    # Annotated image
    ann = frame.copy()
    color = (80, 80, 255) if label == "FAKE" else (80, 220, 80)
    cv2.rectangle(ann, (x,y), (x+w,y+h), color, 2)
    cv2.putText(ann, f"{label} {conf:.0%}", (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX, .7, color, 2)
    ann_rgb = cv2.cvtColor(ann, cv2.COLOR_BGR2RGB)

    # Create mock heatmap
    hm = np.random.rand(64, 64)
    hm_c = cv2.applyColorMap(np.uint8(255*hm), cv2.COLORMAP_JET)
    hm_rgb = cv2.cvtColor(hm_c, cv2.COLOR_BGR2RGB)
    hm_b64 = to_b64(hm_rgb)

    return {
        "label":           label,
        "confidence":      round(conf, 4),
        "real_prob":       round((1 - conf) * 100, 2),
        "fake_prob":       round(conf * 100, 2),
        "processing_time": elapsed,
        "annotated":       to_b64(ann_rgb),
        "original":        to_b64(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)),
        "heatmap":         hm_b64,
        "overlay":         hm_b64,
    }

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": True, "version": "2.1.0-mock"}

@app.post("/predict/webcam")
async def predict_webcam(file: UploadFile = File(...)):
    """Accepts a single webcam frame (JPEG) and returns mock prediction."""
    data  = await file.read()
    arr   = np.frombuffer(data, np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if frame is None:
        return JSONResponse({"error": "Invalid frame."}, status_code=400)
    
    result = mock_predict(frame)
    return result

@app.post("/predict/image")
async def predict_image(file: UploadFile = File(...)):
    data  = await file.read()
    arr   = np.frombuffer(data, np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if frame is None:
        return JSONResponse({"error": "Invalid image file."}, status_code=400)
    
    result = mock_predict(frame)
    return result

@app.post("/predict/video")
async def predict_video(file: UploadFile = File(...)):
    data  = await file.read()
    tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tfile.write(data); tfile.close()

    cap   = cv2.VideoCapture(tfile.name)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    fake_c = real_c = frame_n = 0
    first_result = None
    t0 = time.time()

    # Simulate processing every 10th frame
    while True:
        ret, frame = cap.read()
        if not ret: break
        if frame_n % 10 == 0:
            r = mock_predict(frame)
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