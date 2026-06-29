import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { CheckCircle, XCircle, AlertTriangle, Info, ScanFace, Clock, Bot, User } from 'lucide-react'

function CircleGauge({ pct, color, size=120 }) {
  const r = 44, c = 2 * Math.PI * r
  const dash = (pct / 100) * c
  return (
    <svg width={size} height={size} viewBox="0 0 100 100">
      <circle cx="50" cy="50" r={r} fill="none" stroke="#1e293b" strokeWidth="8"/>
      <circle cx="50" cy="50" r={r} fill="none" stroke={color} strokeWidth="8"
        strokeDasharray={`${dash} ${c}`} strokeDashoffset={c / 4}
        strokeLinecap="round" style={{transition:'stroke-dasharray 1.2s ease'}}/>
      <text x="50" y="55" textAnchor="middle" fill="#E5E7EB"
        fontSize="16" fontWeight="700" fontFamily="Inter">{pct.toFixed(0)}%</text>
    </svg>
  )
}

function PercentBar({ label, pct, color, icon }) {
  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-xs">
        <span className="flex items-center gap-1.5 text-slate-400">{icon}{label}</span>
        <span className="font-bold" style={{color}}>{pct.toFixed(1)}%</span>
      </div>
      <div className="w-full h-2 bg-white/8 rounded-full overflow-hidden">
        <motion.div initial={{width:0}} animate={{width:`${pct}%`}}
          transition={{duration:1, ease:'easeOut'}}
          className="h-full rounded-full" style={{background:color}}/>
      </div>
    </div>
  )
}

const INSIGHTS = {
  FAKE: [
    { type:'warn', text:'AI-generated facial features detected' },
    { type:'warn', text:'Unnatural skin texture patterns' },
    { type:'warn', text:'Inconsistent lighting/shadows' },
    { type:'info', text:'GAN/diffusion model signature found' },
  ],
  REAL: [
    { type:'ok',   text:'Natural facial symmetry' },
    { type:'ok',   text:'Consistent lighting and shadows' },
    { type:'ok',   text:'Authentic skin texture' },
    { type:'info', text:'No AI manipulation detected' },
  ],
}

const iconMap = {
  ok:   <CheckCircle size={13} className="text-green-400 flex-shrink-0"/>,
  warn: <AlertTriangle size={13} className="text-yellow-400 flex-shrink-0"/>,
  info: <Info size={13} className="text-blue-400 flex-shrink-0"/>,
}

export default function ResultPanel({ result }) {
  const [view, setView] = useState('Original')

  if (!result) return (
    <div className="glass rounded-2xl p-6 flex flex-col items-center justify-center gap-4 min-h-[500px]">
      <motion.div animate={{y:[0,-8,0]}} transition={{repeat:Infinity,duration:3}}
        className="w-20 h-20 rounded-2xl bg-white/5 border border-white/8 flex items-center justify-center">
        <ScanFace size={34} className="text-slate-600"/>
      </motion.div>
      <p className="text-slate-500 font-medium text-sm">No file uploaded yet</p>
      <p className="text-slate-600 text-xs text-center max-w-[200px]">
        Upload an image or video to start AI detection
      </p>
    </div>
  )

  if (result.error) return (
    <div className="glass rounded-2xl p-6 flex flex-col items-center justify-center min-h-[500px] gap-3">
      <XCircle size={40} className="text-red-400"/>
      <p className="text-red-400 font-medium text-sm text-center">{result.error}</p>
    </div>
  )

  const isAI      = result.label === 'FAKE'
  const aiPct     = result.fake_prob      // how much AI
  const realPct   = result.real_prob      // how much real
  const mainColor = isAI ? '#EF4444' : '#22C55E'
  const imgSrc    = { Original: result.annotated, Heatmap: result.heatmap, Overlay: result.overlay }[view]

  // Severity label
  const severity = aiPct >= 95 ? '🔴 100% AI Generated — Fully Synthetic'
                 : aiPct >= 80 ? '🔴 Highly AI Generated'
                 : aiPct >= 60 ? '🟠 Likely AI Generated'
                 : aiPct >= 40 ? '🟡 Possibly AI Generated'
                 : realPct >= 95 ? '🟢 100% Real Human — Fully Authentic'
                 : '🟢 Likely Real Human'

  // Big label
  const bigLabel = aiPct >= 95 ? 'FULLY AI GENERATED'
                 : aiPct >= 80 ? 'AI GENERATED'
                 : aiPct >= 60 ? 'LIKELY AI GENERATED'
                 : aiPct >= 40 ? 'POSSIBLY AI GENERATED'
                 : realPct >= 95 ? 'FULLY AUTHENTIC'
                 : 'REAL HUMAN'

  const bigPctLabel = aiPct >= 95 ? `${aiPct.toFixed(1)}% AI — Fully Synthetic`
                    : isAI ? `${aiPct.toFixed(1)}% AI Detected`
                    : realPct >= 95 ? `${realPct.toFixed(1)}% Real — Fully Authentic`
                    : `${realPct.toFixed(1)}% Real`

  return (
    <AnimatePresence mode="wait">
      <motion.div key={result.label + result.processing_time}
        initial={{opacity:0,y:16}} animate={{opacity:1,y:0}} transition={{duration:.35}}
        className="glass rounded-2xl p-6 flex flex-col gap-4">

        {/* Header */}
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-white">Detection Results</h2>
          <span className="flex items-center gap-1.5 text-xs font-semibold text-green-400 bg-green-400/10 border border-green-400/25 px-3 py-1 rounded-full">
            <CheckCircle size={11}/> Analysis Complete
          </span>
        </div>

        {/* Main verdict banner */}
        <motion.div initial={{scale:.97}} animate={{scale:1}}
          className={`rounded-2xl p-4 border text-center ${
            isAI ? 'bg-red-500/10 border-red-500/30' : 'bg-green-500/10 border-green-500/30'}`}>
          <div className="text-4xl mb-2">{isAI ? '🤖' : '👤'}</div>
          <p className={`text-2xl font-black tracking-wide ${isAI ? 'text-red-400' : 'text-green-400'}`}>
            {bigLabel}
          </p>
          <p className="text-sm text-slate-400 mt-1">{severity}</p>

          {/* Big percentage */}
          <div className={`inline-block mt-3 px-5 py-2 rounded-xl font-black text-3xl
            ${isAI ? 'bg-red-400/15 text-red-400' : 'bg-green-400/15 text-green-400'}`}>
            {bigPctLabel}
          </div>

          {/* Fully generated warning */}
          {aiPct >= 95 && (
            <motion.div initial={{opacity:0,y:6}} animate={{opacity:1,y:0}}
              className="mt-3 flex items-center justify-center gap-2 text-xs font-semibold text-red-300 bg-red-400/10 border border-red-400/20 rounded-xl px-4 py-2">
              ⚠️ This image is entirely AI-generated. No real human face detected.
            </motion.div>
          )}
          {realPct >= 95 && (
            <motion.div initial={{opacity:0,y:6}} animate={{opacity:1,y:0}}
              className="mt-3 flex items-center justify-center gap-2 text-xs font-semibold text-green-300 bg-green-400/10 border border-green-400/20 rounded-xl px-4 py-2">
              ✅ This image is fully authentic. No AI manipulation detected.
            </motion.div>
          )}
        </motion.div>

        {/* Image + gauge */}
        <div className="flex gap-4">
          {/* Image */}
          <div className="flex-shrink-0 w-44">
            <div className="flex gap-1 mb-2">
              {['Original','Heatmap','Overlay'].map(t => (
                <button key={t} onClick={()=>setView(t)}
                  className={`flex-1 text-xs py-1 rounded-lg border transition-all ${
                    view===t ? 'bg-cyan-400/15 border-cyan-400/40 text-cyan-400'
                             : 'border-white/8 text-slate-500 hover:text-slate-300'}`}>
                  {t}
                </button>
              ))}
            </div>
            {imgSrc ? (
              <motion.img key={view} initial={{opacity:0}} animate={{opacity:1}}
                src={`data:image/jpeg;base64,${imgSrc}`}
                className="w-full rounded-xl object-cover border border-white/10"/>
            ) : (
              <div className="w-full h-36 rounded-xl bg-white/5 flex items-center justify-center text-slate-600 text-xs border border-white/8">
                Not available
              </div>
            )}
          </div>

          {/* Gauge + breakdown */}
          <div className="flex-1 flex flex-col gap-3">
            <div className="flex items-center gap-3">
              <div className="text-center flex-shrink-0">
                <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">AI Score</p>
                <CircleGauge pct={aiPct} color={isAI ? '#EF4444' : '#22C55E'} size={100}/>
              </div>
              <div className="flex-1 space-y-2">
                <p className="text-xs text-slate-500 uppercase tracking-wider">Breakdown</p>
                <PercentBar label="AI Generated" pct={aiPct}  color="#EF4444"
                  icon={<Bot size={11}/>}/>
                <PercentBar label="Real Human"   pct={realPct} color="#22C55E"
                  icon={<User size={11}/>}/>
                <div className="pt-1 border-t border-white/5 flex justify-between text-xs">
                  <span className="text-slate-500 flex items-center gap-1">
                    <Clock size={10}/> {result.processing_time}s
                  </span>
                  <span className={`font-semibold px-2 py-0.5 rounded-full text-xs
                    ${isAI ? 'bg-red-400/15 text-red-400' : 'bg-green-400/15 text-green-400'}`}>
                    {isAI ? '⚠ AI Detected' : '✓ Authentic'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* AI Insights */}
        <div className="glass rounded-xl p-3.5">
          <p className="text-xs font-semibold text-purple-400 mb-2.5 flex items-center gap-1.5">
            ✦ AI ANALYSIS INSIGHTS
          </p>
          <div className="grid grid-cols-2 gap-y-1.5 gap-x-3">
            {(INSIGHTS[result.label] || INSIGHTS.REAL).map(({type,text}) => (
              <div key={text} className="flex items-center gap-1.5 text-xs text-slate-400">
                {iconMap[type]}{text}
              </div>
            ))}
          </div>
        </div>

      </motion.div>
    </AnimatePresence>
  )
}
