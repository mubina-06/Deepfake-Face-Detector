import { motion } from 'framer-motion'
import { CheckCircle, XCircle, Clock, Trash2, ScanFace } from 'lucide-react'

export default function History({ history, onClear }) {
  if (!history || history.length === 0) return (
    <div className="glass rounded-2xl p-10 flex flex-col items-center justify-center min-h-[400px] gap-4">
      <motion.div animate={{y:[0,-8,0]}} transition={{repeat:Infinity,duration:3}}
        className="w-20 h-20 rounded-2xl bg-white/5 border border-white/8 flex items-center justify-center">
        <ScanFace size={34} className="text-slate-600"/>
      </motion.div>
      <p className="text-slate-500 font-medium">No analyses yet</p>
      <p className="text-slate-600 text-sm">Your detection history will appear here</p>
    </div>
  )

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold text-white flex items-center gap-2">
          <Clock size={18} className="text-cyan-400"/> Detection History
        </h2>
        <button onClick={onClear}
          className="flex items-center gap-2 text-xs text-slate-500 hover:text-red-400 transition-colors glass px-3 py-1.5 rounded-lg border border-white/8">
          <Trash2 size={13}/> Clear All
        </button>
      </div>

      <div className="space-y-3">
        {history.map((item, i) => (
          <motion.div key={i} initial={{opacity:0,x:-20}} animate={{opacity:1,x:0}}
            transition={{delay:i*0.05}}
            className="glass rounded-xl p-4 flex items-center gap-4 border border-white/5 hover:border-white/10 transition-all">
            {/* Thumbnail */}
            {item.annotated ? (
              <img src={`data:image/jpeg;base64,${item.annotated}`}
                className="w-14 h-14 rounded-lg object-cover border border-white/10 flex-shrink-0"/>
            ) : (
              <div className="w-14 h-14 rounded-lg bg-white/5 flex items-center justify-center flex-shrink-0">
                <ScanFace size={20} className="text-slate-600"/>
              </div>
            )}

            {/* Info */}
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-1">
                {item.label === 'REAL'
                  ? <CheckCircle size={14} className="text-green-400"/>
                  : <XCircle size={14} className="text-red-400"/>}
                <span className={`text-sm font-semibold ${item.label==='REAL' ? 'text-green-400' : 'text-red-400'}`}>
                  {item.label}
                </span>
                <span className="text-xs text-slate-500">
                  {item.label==='REAL' ? `${item.real_prob}% real` : `${item.fake_prob}% fake`}
                </span>
              </div>
              <p className="text-xs text-slate-500 truncate">{item.filename || 'Uploaded file'}</p>
            </div>

            {/* Time */}
            <div className="text-right flex-shrink-0">
              <p className="text-xs text-slate-500">{item.processing_time}s</p>
              <p className="text-xs text-slate-600 mt-0.5">{item.timestamp}</p>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
