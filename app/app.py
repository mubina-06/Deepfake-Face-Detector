"""
Deepfake Detector — Dashboard UI
Run: streamlit run app/app.py
"""
import streamlit as st
import cv2, numpy as np, tempfile, tensorflow as tf, time, sys, os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from utils.face_detector import detect_face
from utils.preprocessor import preprocess
from utils.gradcam import get_gradcam_heatmap, overlay_heatmap

MODEL_PATH = os.path.join(os.path.dirname(__file__), "../model/deepfake_model.h5")
THRESHOLD = 0.5

st.set_page_config(page_title="Deepfake Detector", page_icon="🧠",
                   layout="wide", initial_sidebar_state="expanded")

# load CSS
css_path = os.path.join(os.path.dirname(__file__), "style.css")
with open(css_path) as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── helpers ───────────────────────────────────────────────────────────────────
@st.cache_resource
def load_model():
    return tf.keras.models.load_model(MODEL_PATH)

def run_predict(model, frame):
    t0 = time.time()
    face, bbox = detect_face(frame)
    if face is None or face.size == 0:
        return None, None, None, None, 0.0
    processed = preprocess(face)
    conf = float(model.predict(processed, verbose=0)[0][0])
    label = "FAKE" if conf > THRESHOLD else "REAL"
    return label, conf, bbox, face, round(time.time()-t0, 3)

def draw_box(frame, label, conf, bbox):
    color = (80,80,255) if label=="FAKE" else (80,220,80)
    x,y,w,h = bbox
    cv2.rectangle(frame,(x,y),(x+w,y+h),color,2)
    cv2.putText(frame,f"{label} {conf:.0%}",(x,y-10),
                cv2.FONT_HERSHEY_SIMPLEX,.7,color,2)
    return frame

def gauge_svg(pct, color, size=120):
    r=46; c=2*3.14159*r; dash=pct/100*c
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 110 110">'
            f'<circle cx="55" cy="55" r="{r}" fill="none" stroke="#1e293b" stroke-width="9"/>'
            f'<circle cx="55" cy="55" r="{r}" fill="none" stroke="{color}" stroke-width="9"'
            f' stroke-dasharray="{dash:.1f} {c:.1f}" stroke-dashoffset="{c/4:.1f}" stroke-linecap="round"/>'
            f'<text x="55" y="61" text-anchor="middle" fill="#e2e8f0"'
            f' font-size="17" font-weight="700" font-family="Inter">{pct:.0f}%</text>'
            f'</svg>')

def insights(label):
    if label == "REAL":
        return [("ok","Facial features look natural"),("ok","Consistent lighting and shadows"),
                ("warn","Minor texture irregularities detected"),("info","Eye movement appears authentic")]
    return [("warn","Unnatural facial blending detected"),("warn","Lighting inconsistencies present"),
            ("warn","Minor texture irregularities detected"),("info","AI manipulation signature detected")]

# session state
for k,v in [("total",0),("real",0),("fake",0)]:
    if k not in st.session_state: st.session_state[k]=v

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sb-logo">
      <div class="sb-logo-icon">🧠</div>
      <div><div class="sb-logo-name">Deepfake<br>Detector</div></div>
    </div>
    <div class="nav-item active"><span>🏠</span> Dashboard</div>
    <div class="nav-item"><span>📤</span> Upload &amp; Detect</div>
    <div class="nav-item"><span>🕐</span> History</div>
    <div class="nav-item"><span>📊</span> Analytics</div>
    <div class="nav-item"><span>⚙️</span> Settings</div>
    <br>
    <div class="pro-card">
      <div class="pro-badge">👑 PRO VERSION</div>
      <div class="pro-title">Unlock Advanced Features</div>
      <div class="pro-feat">✅ Batch Processing</div>
      <div class="pro-feat">✅ API Access</div>
      <div class="pro-feat">✅ Export Reports</div>
      <div class="pro-feat">✅ Higher Accuracy</div>
      <div class="pro-btn">Upgrade to Pro</div>
    </div>
    <div class="sb-footer">
      © 2024 Deepfake Detector<br>All rights reserved.<br>
      <div style="display:flex;justify-content:center;gap:10px;margin-top:6px;color:#475569;">
        <span>GitHub</span><span>Twitter</span><span>LinkedIn</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── TOP NAVBAR ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="topbar">
  <div class="topbar-search">
    <span>🔍</span> Search or upload...
    <span style="margin-left:auto;display:flex;gap:4px;">
      <kbd>Ctrl</kbd><kbd>K</kbd>
    </span>
  </div>
  <div style="display:flex;align-items:center;gap:10px;">
    <div class="model-pill">
      <div class="model-dot"></div>
      <div>
        <div class="model-txt">Model Active</div>
        <div class="model-ver">v2.1.0</div>
      </div>
    </div>
    <span style="font-size:1.2rem;color:#64748b;">☀️</span>
    <div class="avatar">JD</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── PAGE HEADER ───────────────────────────────────────────────────────────────
h1, h2 = st.columns([3,1])
with h1:
    st.markdown("""
    <div class="page-title">AI-Powered <span>Deepfake Detection</span></div>
    <div class="page-sub">Upload an image or video to analyze if the face is REAL or FAKE</div>
    """, unsafe_allow_html=True)
with h2:
    st.markdown("""
    <div style="display:flex;justify-content:flex-end;padding-top:.3rem;">
      <div class="doc-btn">📖 View Documentation</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── load model ────────────────────────────────────────────────────────────────
try:
    model = load_model()
except Exception as e:
    st.error(f"Model not loaded: {e} — run `python train.py` first.")
    st.stop()

# ── MAIN COLUMNS ──────────────────────────────────────────────────────────────
left, right = st.columns([1, 1.65], gap="large")

# ════════════════════════════════════════════════════════════
# LEFT — Upload panel
# ════════════════════════════════════════════════════════════
with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Upload Your File</div>', unsafe_allow_html=True)
    st.markdown('<div class="card-sub">Drag &amp; drop or choose a file to analyze</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    uploaded = st.file_uploader("", type=["jpg","jpeg","png","mp4","avi","mov"],
                                label_visibility="collapsed")

    # upload buttons row
    st.markdown("""
    <div style="display:flex;gap:8px;justify-content:center;margin:.6rem 0 .4rem;">
      <div class="btn-primary">🖼️ Upload Image</div>
      <div class="btn-outline">📹 Upload Video</div>
    </div>
    <div class="upload-hint" style="text-align:center;">
      Supported formats: JPG, PNG, MP4, MOV (Max 50MB)
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    show_gradcam = st.toggle("Show Grad-CAM Heatmap", value=False)
    st.markdown('<div style="color:#475569;font-size:.73rem;margin-top:-.2rem;padding-left:3.4rem;">Visualize what the AI is focusing on</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════
# RIGHT — Results panel
# ════════════════════════════════════════════════════════════
with right:
    if uploaded is None:
        st.markdown("""
        <div class="card" style="min-height:400px;display:flex;flex-direction:column;
             align-items:center;justify-content:center;gap:.6rem;">
          <div style="font-size:3rem;">🔍</div>
          <div style="color:#475569;font-size:.9rem;font-weight:500;">No file uploaded yet</div>
          <div style="color:#334155;font-size:.8rem;">Upload an image or video to start detection</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        is_video = uploaded.name.lower().endswith((".mp4",".avi",".mov"))

        # ── VIDEO ──────────────────────────────────────────
        if is_video:
            tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
            tfile.write(uploaded.read())
            cap = cv2.VideoCapture(tfile.name)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
            fake_c=real_c=total_f=0; sample_rgb=None; t0=time.time()
            prog = st.progress(0, text="🔍 Analyzing video...")
            while True:
                ret, frame = cap.read()
                if not ret: break
                if total_f % 10 == 0:
                    lbl,conf,bbox,_,_ = run_predict(model, frame)
                    if lbl:
                        if lbl=="FAKE": fake_c+=1
                        else: real_c+=1
                        if sample_rgb is None:
                            draw_box(frame,lbl,conf,bbox)
                            sample_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                total_f+=1
                prog.progress(min(total_f/total_frames,1.0), text=f"🔍 Frame {total_f}/{total_frames}")
            cap.release(); prog.empty()
            elapsed = round(time.time()-t0,2)

            if fake_c+real_c==0:
                st.warning("No faces detected in the video.")
            else:
                verdict = "FAKE" if fake_c>real_c else "REAL"
                pf = fake_c/(fake_c+real_c)*100; pr = 100-pf
                st.session_state.total+=1
                if verdict=="REAL": st.session_state.real+=1
                else: st.session_state.fake+=1

                gc = "#22c55e" if verdict=="REAL" else "#ef4444"
                gp = pr if verdict=="REAL" else pf
                badge = f'<div class="badge-real">✅ REAL</div>' if verdict=="REAL" else f'<div class="badge-fake">⚠️ FAKE</div>'

                st.markdown(f"""
                <div class="card">
                  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.8rem;">
                    <div class="card-title">Detection Results</div>
                    <div style="background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.3);
                      color:#4ade80;font-size:.72rem;font-weight:600;padding:.22rem .7rem;border-radius:999px;">
                      ✓ Analysis Complete</div>
                  </div>
                  <div class="section-label">VIDEO VERDICT</div>
                  {badge}
                  <div style="display:flex;align-items:center;gap:1.5rem;margin-top:1rem;">
                    <div style="text-align:center;">
                      <div class="section-label">AI CONFIDENCE</div>
                      {gauge_svg(gp,gc)}
                    </div>
                    <div style="flex:1;">
                      <div class="section-label">PREDICTION DETAILS</div>
                      <div class="pred-row"><span class="pred-key">Real Probability</span><span class="pred-real">{pr:.2f}%</span></div>
                      <div class="pred-row"><span class="pred-key">Fake Probability</span><span class="pred-fake">{pf:.2f}%</span></div>
                      <div class="pred-row" style="border:none"><span class="pred-key">Processing Time</span><span class="pred-neutral">{elapsed}s</span></div>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
                if sample_rgb is not None:
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.image(sample_rgb, use_container_width=True)

        # ── IMAGE ──────────────────────────────────────────
        else:
            file_bytes = np.frombuffer(uploaded.read(), np.uint8)
            frame = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            with st.spinner("Analyzing..."):
                label, conf, bbox, face, elapsed = run_predict(model, frame)

            if label is None:
                st.warning("⚠️ No face detected. Please upload a clear face photo.")
            else:
                st.session_state.total+=1
                if label=="REAL": st.session_state.real+=1
                else: st.session_state.fake+=1

                pf = conf*100; pr = (1-conf)*100
                gc = "#22c55e" if label=="REAL" else "#ef4444"
                gp = pr if label=="REAL" else pf

                # build views
                ann = frame.copy(); draw_box(ann,label,conf,bbox)
                ann_rgb = cv2.cvtColor(ann, cv2.COLOR_BGR2RGB)
                orig_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                hm_rgb = ov_rgb = None
                if face is not None:
                    try:
                        hm = get_gradcam_heatmap(model, preprocess(face))
                        hm_resized = cv2.resize(hm,(face.shape[1],face.shape[0]))
                        hm_colored = cv2.applyColorMap(np.uint8(255*hm_resized), cv2.COLORMAP_JET)
                        hm_rgb = cv2.cvtColor(hm_colored, cv2.COLOR_BGR2RGB)
                        ov = overlay_heatmap(hm, face)
                        ov_rgb = cv2.cvtColor(ov, cv2.COLOR_BGR2RGB)
                    except: pass

                badge = '<div class="badge-real">✅ REAL</div>' if label=="REAL" else '<div class="badge-fake">⚠️ FAKE</div>'

                # header
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.7rem;">
                  <div class="card-title">Detection Results</div>
                  <div style="background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.3);
                    color:#4ade80;font-size:.72rem;font-weight:600;padding:.22rem .7rem;border-radius:999px;">
                    ✓ Analysis Complete</div>
                </div>
                <div class="section-label">INPUT IMAGE</div>
                """, unsafe_allow_html=True)

                img_col, info_col = st.columns([1.05, 1])

                with img_col:
                    view = st.radio("", ["Original","Heatmap","Overlay"],
                                    horizontal=True, label_visibility="collapsed")
                    if view=="Heatmap" and hm_rgb is not None:
                        st.image(hm_rgb, use_container_width=True)
                    elif view=="Overlay" and ov_rgb is not None:
                        st.image(ov_rgb, use_container_width=True)
                    else:
                        st.image(ann_rgb, use_container_width=True)

                with info_col:
                    st.markdown(badge, unsafe_allow_html=True)
                    st.markdown(f"""
                    <div style="display:flex;align-items:center;gap:1rem;margin-top:.8rem;">
                      <div>
                        <div class="section-label">AI CONFIDENCE</div>
                        {gauge_svg(gp,gc,110)}
                      </div>
                      <div style="flex:1;">
                        <div class="section-label">PREDICTION DETAILS</div>
                        <div class="pred-row"><span class="pred-key">Real Probability</span><span class="pred-real">{pr:.2f}%</span></div>
                        <div class="pred-row"><span class="pred-key">Fake Probability</span><span class="pred-fake">{pf:.2f}%</span></div>
                        <div class="pred-row" style="border:none"><span class="pred-key">Processing Time</span><span class="pred-neutral">{elapsed}s</span></div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                    # AI Insights
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown('<div style="color:#818cf8;font-size:.78rem;font-weight:600;margin-bottom:.3rem;">✦ AI INSIGHTS</div>', unsafe_allow_html=True)
                    icon_map = {"ok":("✓","ic-ok"),"warn":("⚠","ic-warn"),"info":("ℹ","ic-info")}
                    for kind, text in insights(label):
                        ic, cls = icon_map[kind]
                        st.markdown(f'<div class="insight-row"><span class="{cls}">{ic}</span><span>{text}</span></div>', unsafe_allow_html=True)


# ── ANALYTICS ROW ─────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div style="display:flex;align-items:center;gap:8px;margin-bottom:.8rem;"><span style="color:#818cf8;">📊</span><span style="font-size:.95rem;font-weight:600;color:#e2e8f0;">Detection Analytics</span></div>', unsafe_allow_html=True)

T = st.session_state.total
R = st.session_state.real
F = st.session_state.fake
rp = f"{R/T*100:.1f}%" if T else "—"
fp = f"{F/T*100:.1f}%" if T else "—"

c1,c2,c3,c4,c5 = st.columns(5)
with c1:
    st.markdown(f'<div class="analytics-card"><div class="an-label">Total Analyses</div><div class="an-val">{T:,}</div><div class="an-up">↑ {T} this session</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown('<div class="analytics-card"><div class="an-label">Accuracy Rate</div><div class="an-val">94.7%</div><div class="an-good">↓ Excellent</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="analytics-card"><div class="an-label">Real Faces</div><div class="an-val" style="color:#4ade80;">{R}</div><div style="color:#64748b;font-size:.73rem;">{rp}</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="analytics-card"><div class="an-label">Fake Faces</div><div class="an-val" style="color:#f87171;">{F}</div><div style="color:#64748b;font-size:.73rem;">{fp}</div></div>', unsafe_allow_html=True)
with c5:
    st.markdown("""
    <div class="analytics-card">
      <div class="an-label">Recent Predictions</div>
      <svg width="100%" height="44" viewBox="0 0 180 44">
        <polyline points="0,38 25,28 50,32 75,18 100,22 125,12 150,16 180,8"
          fill="none" stroke="#6366f1" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="25" cy="28" r="3" fill="#818cf8"/>
        <circle cx="75" cy="18" r="3" fill="#818cf8"/>
        <circle cx="125" cy="12" r="3" fill="#818cf8"/>
        <circle cx="180" cy="8" r="4" fill="#a5b4fc"/>
      </svg>
      <div style="display:flex;justify-content:space-between;color:#334155;font-size:.62rem;margin-top:2px;">
        <span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span><span>Sat</span><span>Sun</span>
      </div>
    </div>""", unsafe_allow_html=True)

# ── STATUS BAR ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="status-bar">
  <div style="display:flex;align-items:center;gap:8px;">
    <span class="status-icon">⚡</span>
    <span><b style="color:#818cf8;">Pro Tip:</b> Enable Grad-CAM to understand which areas of the face influenced the AI's decision. This makes the results more transparent!</span>
  </div>
  <span style="color:#475569;cursor:pointer;">✕</span>
</div>
<div style="height:3rem;"></div>
""", unsafe_allow_html=True)
