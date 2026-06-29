import { useState } from 'react'
import { motion } from 'framer-motion'
import { Settings as SettingsIcon, Server, Sliders, Eye, Save } from 'lucide-react'

export default function Settings({ settings, onSave }) {
  const [apiUrl,     setApiUrl]     = useState(settings?.apiUrl     || 'http://localhost:8000')
  const [threshold,  setThreshold]  = useState(settings?.threshold  || 0.5)
  const [showGradcam,setShowGradcam]= useState(settings?.showGradcam ?? true)
  const [saved, setSaved] = useState(false)

  const save = () => {
    onSave({ apiUrl, threshold, showGradcam })
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="max-w-2xl space-y-5">
      <h2 className="text-lg font-bold text-white flex items-center gap-2">
        <SettingsIcon size={18} className="text-cyan-400"/> Settings
      </h2>

      {/* API Config */}
      <div className="glass rounded-2xl p-5 space-y-4">
        <div className="flex items-center gap-2 mb-1">
          <Server size={15} className="text-cyan-400"/>
          <h3 className="text-sm font-semibold text-white">API Configuration</h3>
        </div>
        <div>
          <label className="text-xs text-slate-500 mb-1.5 block">API Server URL</label>
          <input value={apiUrl} onChange={e=>setApiUrl(e.target.value)}
            className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-2.5 text-sm text-white focus:outline-none focus:border-cyan-400/50 transition-colors"/>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse"/>
          <span className="text-green-400">Connected to {apiUrl}</span>
        </div>
      </div>

      {/* Detection Config */}
      <div className="glass rounded-2xl p-5 space-y-4">
        <div className="flex items-center gap-2 mb-1">
          <Sliders size={15} className="text-purple-400"/>
          <h3 className="text-sm font-semibold text-white">Detection Settings</h3>
        </div>
        <div>
          <div className="flex justify-between mb-2">
            <label className="text-xs text-slate-500">Detection Threshold</label>
            <span className="text-xs text-cyan-400 font-semibold">{threshold.toFixed(2)}</span>
          </div>
          <input type="range" min="0.1" max="0.9" step="0.05"
            value={threshold} onChange={e=>setThreshold(parseFloat(e.target.value))}
            className="w-full accent-cyan-400"/>
          <div className="flex justify-between text-xs text-slate-600 mt-1">
            <span>More sensitive (0.1)</span><span>Less sensitive (0.9)</span>
          </div>
        </div>
      </div>

      {/* Visualization */}
      <div className="glass rounded-2xl p-5">
        <div className="flex items-center gap-2 mb-4">
          <Eye size={15} className="text-purple-400"/>
          <h3 className="text-sm font-semibold text-white">Visualization</h3>
        </div>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm text-white">Show Grad-CAM by default</p>
            <p className="text-xs text-slate-500 mt-0.5">Auto-enable heatmap visualization</p>
          </div>
          <button onClick={()=>setShowGradcam(!showGradcam)}
            className={`w-11 h-6 rounded-full transition-all relative ${showGradcam ? 'bg-cyan-400' : 'bg-slate-700'}`}>
            <span className={`absolute top-0.5 w-5 h-5 bg-white rounded-full shadow transition-all ${showGradcam ? 'left-5' : 'left-0.5'}`}/>
          </button>
        </div>
      </div>

      {/* Save */}
      <button onClick={save}
        className="btn-primary flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-bold text-white">
        <Save size={15}/>
        {saved ? '✓ Saved!' : 'Save Settings'}
      </button>
    </div>
  )
}
