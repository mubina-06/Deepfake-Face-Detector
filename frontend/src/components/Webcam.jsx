import { useRef, useState, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Camera, CameraOff, CheckCircle, XCircle, Loader2, RefreshCw } from 'lucide-react'

const API = 'http://localhost:8000'
const INTERVAL_MS = 1500  // analyze every 1.5s

export default function WebcamDetector() {
  const videoRef    = useRef(null)
  const canvasRef   = useRef(null)
  const intervalRef = useRef(null)

  const [active,    setActive]    = useState(false)
  const [result,    setResult]    = useState(null)
  const [analyzing, setAnalyzing] = useState(false)
  const [error,     setError]     = useState(null)
  const [history,   setHistory]   = useState([])  // last 5 results

  // Start webcam
  const startCam = async () => {
    setError(null)
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true })
      videoRef.current.srcObject = stream
      await videoRef.current.play()
      setActive(true)
    } catch (e) {
      setError('Camera access denied. Please allow camera permissions.')
    }
  }

  // Stop webcam
  const stopCam = () => {
    if (videoRef.current?.srcObject) {
      videoRef.current.srcObject.getTracks().forEach(t => t.stop())
      videoRef.current.srcObject = null
    }
    clearInterval(intervalRef.current)
    setActive(false)
    setResult(null)
    setAnalyzing(false)
  }

  // Capture frame and send to API
  const analyzeFrame = useCallback(async () => {
    if (!videoRef.current || !canvasRef.current || analyzing) return
    const video  = videoRef.current
    const canvas = canvasRef.current
    canvas.width  = video.videoWidth  || 640
    canvas.height = video.videoHeight || 480
    const ctx = canvas.getContext('2d')
    ctx.drawImage(video, 0, 0)

    canvas.toBlob(async (blob) => {
      if (!blob) return
      setAnalyzing(true)
      const form = new FormData()
      form.append('file', blob, 'frame.jpg')
      try {
        const res  = await fetch(`${API}/predict/webcam`, { method:'POST', body:form })
        const data = await res.json()
        if (!data.error) {
          setResult(data)
          setHistory(h => [data, ...h].slice(0, 5))
        }
      } catch { /* silent fail */ }
      setAnalyzing(false)
    }, 'image/jpeg', 0.85)
  }, [analyzing])

  // Auto-analyze loop
  useEffect(() => {
    if (active) {
      intervalRef.current = setInterval(analyzeFrame, INTERVAL_MS)
    } else {
      clearInterval(intervalRef.current)
    }
    return () => clearInterval(intervalRef.current)
  }, [active, analyzeFrame])

  const isReal = result?.label === 'REAL'
  const color  = isReal ? '#22C55E' : '#EF4444'

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold text-white flex items-center gap-2">
          <Camera size={18} className="text-cyan-400"/> Live Webcam Detection
        </h2>
        <div className="flex items-center gap-2">
          {active && (
            <span className="flex items-center gap-1.5 text-xs text-green-400 bg-green-400/10 border border-green-400/25 px-3 py-1 rounded-full">
              <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse"/>
              Live
            </span>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Camera feed */}
        <div className="glass rounded-2xl p-4 flex flex-col gap-4">
          <div className="relative rounded-xl overflow-hidden bg-black aspect-video flex items-center justify-center">
            <video ref={videoRef} className="w-full h-full object-cover" muted playsInline/>
            <canvas ref={canvasRef} className="hidden"/>

            {!active && (
              <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 bg-black/80">
                <CameraOff size={40} className="text-slate-600"/>
                <p className="text-slate-500 text-sm">Camera is off</p>
              </div>
            )}

            {/* Live result overlay */}
            {active && result && (
              <motion.div initial={{opacity:0,y:-10}} animate={{opacity:1,y:0}}
                className="absolute top-3 left-3 right-3 flex items-center justify-between">
                <div className={`flex items-center gap-2 px-3 py-1.5 rounded-xl text-sm font-bold backdrop-blur-sm
                  ${isReal ? 'bg-green-400/20 border border-green-400/40 text-green-400'
                           : 'bg-red-400/20 border border-red-400/40 text-red-400'}`}>
                  {isReal ? <CheckCircle size={14}/> : <XCircle size={14}/>}
                  {isReal ? 'REAL HUMAN' : 'AI GENERATED'}
                  <span className="text-xs opacity-75">
                    {isReal ? result.real_prob : result.fake_prob}%
                  </span>
                </div>
                {analyzing && (
                  <div className="bg-black/60 backdrop-blur-sm px-2 py-1 rounded-lg">
                    <Loader2 size={14} className="text-cyan-400 animate-spin"/>
                  </div>
                )}
              </motion.div>
            )}

            {/* Scanning animation */}
            {active && (
              <motion.div className="absolute inset-0 pointer-events-none"
                animate={{opacity:[0.3,0.6,0.3]}} transition={{repeat:Infinity,duration:2}}>
                <div className="absolute inset-x-0 h-0.5 bg-gradient-to-r from-transparent via-cyan-400 to-transparent"
                  style={{top:'50%'}}/>
              </motion.div>
            )}
          </div>

          {/* Controls */}
          <div className="flex gap-3">
            {!active ? (
              <button onClick={startCam}
                className="btn-primary flex-1 py-2.5 rounded-xl text-sm font-bold text-white flex items-center justify-center gap-2">
                <Camera size={15}/> Start Camera
              </button>
            ) : (
              <>
                <button onClick={stopCam}
                  className="flex-1 py-2.5 rounded-xl bg-red-400/10 border border-red-400/25 text-red-400 text-sm font-medium hover:bg-red-400/20 transition-all flex items-center justify-center gap-2">
                  <CameraOff size={14}/> Stop
                </button>
                <button onClick={analyzeFrame}
                  className="flex-1 py-2.5 rounded-xl bg-cyan-400/10 border border-cyan-400/25 text-cyan-400 text-sm font-medium hover:bg-cyan-400/20 transition-all flex items-center justify-center gap-2">
                  <RefreshCw size={14}/> Analyze Now
                </button>
              </>
            )}
          </div>

          {error && <p className="text-red-400 text-xs text-center">{error}</p>}
          <p className="text-xs text-slate-600 text-center">
            Auto-analyzes every {INTERVAL_MS/1000}s • Requires camera permission
          </p>
        </div>

        {/* Results panel */}
        <div className="glass rounded-2xl p-5 flex flex-col gap-4">
          <h3 className="text-sm font-semibold text-white">Live Results</h3>

          {!result ? (
            <div className="flex-1 flex flex-col items-center justify-center gap-3 min-h-[200px]">
              <motion.div animate={{scale:[1,1.05,1]}} transition={{repeat:Infinity,duration:2}}
                className="w-16 h-16 rounded-2xl bg-white/5 border border-white/8 flex items-center justify-center">
                <Camera size={28} className="text-slate-600"/>
              </motion.div>
              <p className="text-slate-500 text-sm">Start camera to begin detection</p>
            </div>
          ) : (
            <AnimatePresence mode="wait">
              <motion.div key={result.processing_time}
                initial={{opacity:0,scale:.97}} animate={{opacity:1,scale:1}}
                className="space-y-4">

                {/* Main verdict */}
                <div className={`p-4 rounded-xl border text-center
                  ${isReal ? 'bg-green-400/8 border-green-400/25' : 'bg-red-400/8 border-red-400/25'}`}>
                  <div className="text-3xl mb-1">{isReal ? '✅' : '⚠️'}</div>
                  <p className={`text-xl font-bold ${isReal ? 'text-green-400' : 'text-red-400'}`}>
                    {isReal ? '👤 REAL HUMAN' : '🤖 AI GENERATED'}
                  </p>
                  <p className="text-xs text-slate-500 mt-1">
                    {isReal ? `${result.real_prob}% real confidence` : `${result.fake_prob}% AI confidence`}
                  </p>
                </div>

                {/* Stats */}
                <div className="grid grid-cols-2 gap-3">
                  {[
                    ['Real Prob', `${result.real_prob}%`, 'text-green-400'],
                    ['Fake Prob', `${result.fake_prob}%`, 'text-red-400'],
                    ['Speed',     `${result.processing_time}s`, 'text-cyan-400'],
                    ['Status',    analyzing ? 'Scanning...' : 'Ready', 'text-slate-300'],
                  ].map(([k,v,cls]) => (
                    <div key={k} className="glass rounded-xl p-3 text-center">
                      <p className={`text-sm font-bold ${cls}`}>{v}</p>
                      <p className="text-xs text-slate-500 mt-0.5">{k}</p>
                    </div>
                  ))}
                </div>

                {/* Annotated frame */}
                {result.annotated && (
                  <div>
                    <p className="text-xs text-slate-500 mb-2">Last analyzed frame</p>
                    <img src={`data:image/jpeg;base64,${result.annotated}`}
                      className="w-full rounded-xl border border-white/10 object-cover"/>
                  </div>
                )}
              </motion.div>
            </AnimatePresence>
          )}

          {/* Mini history */}
          {history.length > 1 && (
            <div>
              <p className="text-xs text-slate-500 mb-2">Recent ({history.length})</p>
              <div className="flex gap-1.5">
                {history.slice(0,5).map((h,i) => (
                  <div key={i} className={`flex-1 h-1.5 rounded-full ${h.label==='REAL' ? 'bg-green-400' : 'bg-red-400'}`}/>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
