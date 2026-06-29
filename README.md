# 🧠 Deepfake Face Detector

AI-powered deepfake detection system that detects whether a face is **Real** or **AI Generated**.

![Deepfake Detector](https://img.shields.io/badge/Status-Working-green) ![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![React](https://img.shields.io/badge/React-18-blue) ![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 💻 Requirements

Before running, make sure you have installed:

| Tool | Version | Download |
|------|---------|----------|
| Python | 3.10+ | https://www.python.org/downloads/ |
| Node.js | 18+ | https://nodejs.org/ |
| Git | Latest | https://git-scm.com/ |

---

## 🚀 Quick Start

### Option 1: Full Setup (Recommended)
```bash
# Clone the repository
git clone https://github.com/yourusername/deepfake-detector.git
cd deepfake-detector

# Install Python dependencies
pip install -r requirements.txt

# Install Node.js dependencies
cd frontend
npm install
cd ..

# Start the application
python api.py  # Terminal 1: API server
npm run dev    # Terminal 2: Frontend (in frontend/ folder)
```

### Option 2: Quick Demo (Low Resources)
```bash
# Start basic API (no heavy dependencies)
python basic_api.py

# Open demo.html in your browser
# Visit: http://localhost:8000/demo.html
```

---

## 🎯 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Check API status |
| `/predict/image` | POST | Analyze single image |
| `/predict/video` | POST | Analyze video file |
| `/predict/webcam` | POST | Real-time webcam feed |

---

## 📱 Usage Options

### 1. Web Dashboard (Full Features)
- Upload images/videos
- Real-time webcam detection
- Grad-CAM heatmap visualization
- Detection history and analytics

### 2. Simple Demo (demo.html)
- Basic image upload and detection
- No installation required
- Perfect for testing

### 3. API Integration
```python
import requests

# Upload image for detection
with open('image.jpg', 'rb') as f:
    response = requests.post('http://localhost:8000/predict/image', 
                           files={'file': f})
    result = response.json()
    print(f"Result: {result['label']} ({result['confidence']})")
```

---

## 🛠️ Development Setup

### Available APIs

1. **`api.py`** - Full TensorFlow model (production ready)
2. **`api_mock.py`** - Mock with OpenCV (testing)
3. **`basic_api.py`** - Minimal mock (no dependencies)

### Project Structure

```
deepfake-detector/
├── 📄 README.md           ← You are here
├── 🔧 requirements.txt    ← Python dependencies
├── 📊 api.py              ← Main FastAPI server
├── 🎭 api_mock.py         ← Mock API with OpenCV
├── ⚡ basic_api.py        ← Simple mock API
├── 🎯 demo.html           ← Quick test interface
├── 🤖 train.py            ← Model training
├── 🚀 start.bat           ← Windows launcher
├── 📦 install.bat         ← Windows installer
├── 📁 model/              ← AI model storage
│   └── deepfake_model.h5
├── 🎨 frontend/           ← React dashboard
│   ├── src/
│   │   ├── App.jsx
│   │   └── components/
│   ├── package.json
│   └── vite.config.js
├── 🔧 utils/              ← Helper functions
│   ├── face_detector.py
│   ├── preprocessor.py
│   └── gradcam.py
└── 📊 dataset/            ← Training data (optional)
```

---

## 🎯 Features

- ✅ **Image Detection** - Upload photos for instant analysis
- ✅ **Video Analysis** - Process video files frame by frame  
- ✅ **Live Webcam** - Real-time detection from camera
- ✅ **Grad-CAM Heatmaps** - Visual explanation of AI decisions
- ✅ **Detection History** - Track previous analyses
- ✅ **Analytics Dashboard** - Usage statistics and insights
- ✅ **REST API** - Easy integration with other applications
- ✅ **Multiple Interfaces** - Web app, demo page, or direct API calls

---

## 🔧 Training Your Own Model

```bash
# Prepare your dataset
mkdir -p dataset/real dataset/fake

# Add your images to respective folders
# dataset/real/ - authentic images
# dataset/fake/ - AI-generated images

# Train the model
python train.py --real dataset/real --fake dataset/fake

# The trained model will be saved to model/deepfake_model.h5
```

---

## 🌐 Deployment

### Docker (Coming Soon)
```bash
docker build -t deepfake-detector .
docker run -p 8000:8000 -p 3000:3000 deepfake-detector
```

### Cloud Platforms
- **Heroku**: Deploy with `git push heroku main`
- **Vercel**: Deploy frontend automatically
- **Railway**: One-click deployment

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **TensorFlow** for deep learning framework
- **OpenCV** for computer vision utilities
- **FastAPI** for modern API development
- **React** for interactive user interface

---

## ⚠️ Troubleshooting

**"Cannot connect to API"**
→ Make sure the API server is running on port 8000

**"No face detected"**  
→ Use clear, front-facing photos with good lighting

**"Model not found"**
→ Download or train a model first using `train.py`

**Package installation fails**
→ Try using `basic_api.py` for minimal setup

**Out of disk space**
→ Clear temporary files and free up at least 2GB space

---

## 📞 Support

- 🐛 **Bug Reports**: [GitHub Issues](https://github.com/yourusername/deepfake-detector/issues)
- 💡 **Feature Requests**: [GitHub Discussions](https://github.com/yourusername/deepfake-detector/discussions)
- 📧 **Direct Contact**: your.email@example.com

---

<div align="center">

**🌟 Star this repo if it helped you! 🌟**

Made with ❤️ by [Your Name](https://github.com/yourusername)

</div>
