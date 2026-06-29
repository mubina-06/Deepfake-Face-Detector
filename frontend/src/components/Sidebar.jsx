import { LayoutDashboard, Upload, History, BarChart2, Settings, Brain, Cpu, Camera } from 'lucide-react'

const nav = [
  { icon: LayoutDashboard, label: 'Dashboard',       id: 'dashboard' },
  { icon: Upload,          label: 'Upload & Detect', id: 'upload'    },
  { icon: Camera,          label: 'Live Camera',     id: 'webcam'    },
  { icon: History,         label: 'History',         id: 'history'   },
  { icon: BarChart2,       label: 'Analytics',       id: 'analytics' },
  { icon: Settings,        label: 'Settings',        id: 'settings'  },
]

export default function Sidebar({ active, setActive }) {
  return (
    <aside className="w-56 min-h-screen glass flex flex-col border-r border-white/5 fixed left-0 top-0 z-40 select-none">
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-6">
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-cyan-400 to-purple-600 flex items-center justify-center animate-pulse-neon">
          <Brain size={18} className="text-white" />
        </div>
        <div>
          <div className="text-sm font-bold text-white leading-tight">Deepfake</div>
          <div className="text-xs font-semibold text-cyan-400">Detector</div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 space-y-1">
        {nav.map(({ icon: Icon, label, id }) => (
          <button key={id} onClick={() => setActive(id)}
            className={`nav-item w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-slate-400 ${active === id ? 'active' : ''}`}>
            <Icon size={16} />
            {label}
          </button>
        ))}
      </nav>

      {/* Model info card */}
      <div className="m-3 p-4 rounded-2xl bg-white/5 border border-white/8">
        <div className="flex items-center gap-2 mb-3">
          <Cpu size={13} className="text-cyan-400"/>
          <span className="text-xs font-semibold text-cyan-400">AI Model Info</span>
        </div>
        <div className="space-y-2">
          {[
            ['Model',    'ResNet50V2'],
            ['Version',  'v2.1.0'],
            ['Status',   'Active'],
          ].map(([k,v]) => (
            <div key={k} className="flex justify-between text-xs">
              <span className="text-slate-500">{k}</span>
              <span className={`font-medium ${k==='Status' ? 'text-green-400' : 'text-slate-300'}`}>{v}</span>
            </div>
          ))}
        </div>
        <div className="mt-3">
          <div className="flex justify-between text-xs mb-1">
            <span className="text-slate-500">Accuracy</span>
            <span className="text-cyan-400 font-semibold">94.7%</span>
          </div>
          <div className="w-full h-1.5 bg-white/10 rounded-full overflow-hidden">
            <div className="h-full w-[94.7%] bg-gradient-to-r from-cyan-400 to-purple-500 rounded-full"/>
          </div>
        </div>
      </div>

      <p className="text-center text-xs text-slate-600 pb-4">© 2024 Deepfake Detector</p>
    </aside>
  )
}
