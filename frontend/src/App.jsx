import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Sidebar     from './components/Sidebar'
import Header      from './components/Header'
import UploadPanel from './components/UploadPanel'
import ResultPanel from './components/ResultPanel'
import Analytics   from './components/Analytics'
import History     from './components/History'
import Settings    from './components/Settings'
import WebcamDetector from './components/Webcam'

export default function App() {
  const [active,   setActive]   = useState('dashboard')
  const [dark,     setDark]     = useState(true)
  const [result,   setResult]   = useState(null)
  const [loading,  setLoading]  = useState(false)
  const [history,  setHistory]  = useState([])
  const [stats,    setStats]    = useState({ total:0, real:0, fake:0 })
  const [settings, setSettings] = useState({
    apiUrl: 'http://localhost:8000', threshold: 0.5, showGradcam: true
  })

  const handleResult = (r, filename) => {
    setResult(r)
    if (r && !r.error) {
      setStats(s => ({
        total: s.total + 1,
        real:  s.real  + (r.label==='REAL' ? 1 : 0),
        fake:  s.fake  + (r.label==='FAKE' ? 1 : 0),
      }))
      setHistory(h => [{
        ...r,
        filename,
        timestamp: new Date().toLocaleTimeString(),
      }, ...h].slice(0, 50))
    }
  }

  const page = (key, content) => (
    <motion.div key={key}
      initial={{opacity:0,y:14}} animate={{opacity:1,y:0}} exit={{opacity:0,y:-14}}
      transition={{duration:.28}}>
      {content}
    </motion.div>
  )

  return (
    <div className="flex min-h-screen bg-[#0B0F1A]">
      <Sidebar active={active} setActive={setActive}/>

      <div className="flex-1 ml-56 flex flex-col min-h-screen">
        <Header dark={dark} setDark={setDark}/>

        <main className="flex-1 p-6 space-y-6 pb-16">
          <AnimatePresence mode="wait">

            {(active==='dashboard' || active==='upload') && page('main',
              <>
                {/* Loading overlay */}
                <AnimatePresence>
                  {loading && (
                    <motion.div initial={{opacity:0}} animate={{opacity:1}} exit={{opacity:0}}
                      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm">
                      <div className="glass rounded-2xl p-8 flex flex-col items-center gap-5 border border-cyan-400/20 shadow-[0_0_40px_rgba(0,245,255,0.15)]">
                        <div className="relative w-16 h-16">
                          <div className="absolute inset-0 rounded-full border-4 border-cyan-400/20"/>
                          <div className="absolute inset-0 rounded-full border-4 border-t-cyan-400 animate-spin"/>
                          <div className="absolute inset-2 rounded-full border-2 border-t-purple-400 animate-spin" style={{animationDirection:'reverse',animationDuration:'1.5s'}}/>
                        </div>
                        <div className="text-center">
                          <p className="text-white font-semibold">🧠 Analyzing face...</p>
                          <p className="text-slate-400 text-sm mt-1">Running AI detection model</p>
                        </div>
                        <div className="w-52 h-1.5 bg-white/10 rounded-full overflow-hidden">
                          <motion.div className="h-full bg-gradient-to-r from-cyan-400 to-purple-500 rounded-full"
                            animate={{width:['0%','100%']}} transition={{duration:2,repeat:Infinity,ease:'easeInOut'}}/>
                        </div>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <UploadPanel onResult={handleResult} loading={loading} setLoading={setLoading}
                    apiUrl={settings.apiUrl} defaultGradcam={settings.showGradcam}/>
                  <ResultPanel result={result}/>
                </div>
                <Analytics stats={stats}/>
              </>
            )}

            {active==='analytics' && page('analytics', <Analytics stats={stats} full/>)}

            {active==='webcam' && page('webcam', <WebcamDetector/>)}

            {active==='history' && page('history',
              <History history={history} onClear={()=>setHistory([])}/>
            )}

            {active==='settings' && page('settings',
              <Settings settings={settings} onSave={s=>setSettings(s)}/>
            )}

          </AnimatePresence>
        </main>

        {/* Status bar */}
        <div className="fixed bottom-0 left-56 right-0 glass border-t border-white/5 px-6 py-2.5 flex items-center justify-between text-xs text-slate-500 z-30">
          <span>
            <span className="text-purple-400 font-semibold">⚡ Pro Tip:</span>{' '}
            Enable Grad-CAM to see which facial regions influenced the AI decision.
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse"/>
            API Connected
          </span>
        </div>
      </div>
    </div>
  )
}
