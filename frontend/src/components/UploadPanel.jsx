import { useState, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Upload, ImageIcon, Video, X, Loader2, Sparkles } from 'lucide-react'

export default function UploadPanel({ onResult, loading, setLoading, apiUrl='http://localhost:8000', defaultGradcam=true }) {
  const API = apiUrl
  const [drag, setDrag]       = useState(false)
  const [file, setFile]       = useState(null)
  const [preview, setPreview] = useState(null)
  const [gradcam, setGradcam] = useState(defaultGradcam)
  const imgRef = useRef()
  const vidRef = useRef()

  const handleFile = (f) => {
    if (!f) return
    setFile(f)
    setPreview(URL.createObjectURL(f))
    onResult(null)
  }

  const handleDrop = (e) => {
    e.preventDefault(); setDrag(false)
    handleFile(e.dataTransfer.files[0])
  }

  const analyze = async () => {
    if (!file) return
    setLoading(true)
    const form = new FormData()
    form.append('file', file)
    const isVideo = file.type.startsWith('video')
    try {
      const res  = await fetch(`${API}/predict/${isVideo ? 'video' : 'image'}`, { method:'POST', body:form })
      const data = await res.json()
      onResult({ ...data, gradcam, isVideo }, file.name)
    } catch {
      onResult({ error: 'Cannot connect to API. Make sure api.py is running on port 8000.' }, null)
    }
    setLoading(false)
  }

  const clear = () => { setFile(null); setPreview(null); onResult(null) }

  return (
    <div className="glass rounded-2xl p-6 flex flex-col gap-4 h-full">
      <div>
        <h2 className="text-base font-semibold text-white flex items-center gap-2">
          <Sparkles size={16} className="text-cyan-400"/> Upload Your File
        </h2>
        <p className="text-xs text-slate-500 mt-0.5">Drag & drop or choose a file to analyze</p>
      </div>

      {/* Drop zone */}
      <div
        onDragOver={e=>{e.preventDefault();setDrag(true)}}
        onDragLeave={()=>setDrag(false)}
        onDrop={handleDrop}
        onClick={()=>!file && imgRef.current.click()}
        className={`upload-zone rounded-2xl p-6 flex flex-col items-center justify-center gap-3 cursor-pointer min-h-[180px] ${drag?'drag-over':''}`}
      >
        <AnimatePresence mode="wait">
          {file ? (
            <motion.div key="preview" initial={{opacity:0,scale:.95}} animate={{opacity:1,scale:1}}
              className="w-full text-center">
              {file.type.startsWith('video') ? (
                <video src={preview} className="max-h-36 mx-auto rounded-xl object-cover border border-white/10"/>
              ) : (
                <img src={preview} className="max-h-36 mx-auto rounded-xl object-cover border border-white/10"/>
              )}
              <p className="text-xs text-cyan-400 mt-2 font-medium truncate max-w-[200px] mx-auto">{file.name}</p>
              <p className="text-xs text-slate-600 mt-0.5">{(file.size/1024/1024).toFixed(2)} MB</p>
            </motion.div>
          ) : (
            <motion.div key="empty" initial={{opacity:0}} animate={{opacity:1}}
              className="flex flex-col items-center gap-3">
              <div className="w-16 h-16 rounded-2xl bg-cyan-400/10 border border-cyan-400/20 flex items-center justify-center animate-float">
                <Upload size={26} className="text-cyan-400"/>
              </div>
              <div className="text-center">
                <p className="text-sm font-medium text-slate-300">Drag & Drop Here</p>
                <p className="text-xs text-slate-600 mt-1">or click to browse files</p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <input ref={imgRef} type="file" accept="image/*" className="hidden" onChange={e=>handleFile(e.target.files[0])}/>
      <input ref={vidRef} type="file" accept="video/*" className="hidden" onChange={e=>handleFile(e.target.files[0])}/>

      {/* Upload buttons */}
      <div className="flex gap-3">
        <button onClick={()=>imgRef.current.click()}
          className="flex-1 flex items-center justify-center gap-2 py-2.5 rounded-xl bg-cyan-400/10 border border-cyan-400/25 text-cyan-400 text-sm font-medium hover:bg-cyan-400/20 transition-all">
          <ImageIcon size={14}/> Image
        </button>
        <button onClick={()=>vidRef.current.click()}
          className="flex-1 flex items-center justify-center gap-2 py-2.5 rounded-xl bg-purple-500/10 border border-purple-500/25 text-purple-400 text-sm font-medium hover:bg-purple-500/20 transition-all">
          <Video size={14}/> Video
        </button>
      </div>

      <p className="text-center text-xs text-slate-600">JPG, PNG, MP4, MOV — Max 50MB</p>

      {/* Grad-CAM toggle */}
      <div className="flex items-center justify-between glass rounded-xl px-4 py-3">
        <div>
          <p className="text-sm font-medium text-white">Grad-CAM Heatmap</p>
          <p className="text-xs text-slate-500">Show AI focus regions</p>
        </div>
        <button onClick={()=>setGradcam(!gradcam)}
          className={`w-11 h-6 rounded-full transition-all relative flex-shrink-0 ${gradcam ? 'bg-cyan-400' : 'bg-slate-700'}`}>
          <span className={`absolute top-0.5 w-5 h-5 bg-white rounded-full shadow transition-all ${gradcam ? 'left-5' : 'left-0.5'}`}/>
        </button>
      </div>

      {/* Action buttons */}
      <div className="flex gap-2 mt-auto">
        {file && (
          <button onClick={clear}
            className="p-2.5 rounded-xl glass border border-white/10 text-slate-400 hover:text-red-400 transition-colors flex-shrink-0">
            <X size={16}/>
          </button>
        )}
        <button onClick={analyze} disabled={!file || loading}
          className="btn-primary flex-1 py-3 rounded-xl text-sm font-bold text-white flex items-center justify-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed">
          {loading
            ? <><Loader2 size={16} className="animate-spin"/> Analyzing...</>
            : <><Sparkles size={15}/> Analyze Now</>}
        </button>
      </div>
    </div>
  )
}
