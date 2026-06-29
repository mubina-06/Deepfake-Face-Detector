import { Search, Sun, Moon, Bell } from 'lucide-react'

export default function Header({ dark, setDark }) {
  return (
    <header className="glass border-b border-white/5 px-6 py-3 flex items-center justify-between sticky top-0 z-30">
      <div>
        <h1 className="text-xl font-bold text-white">
          AI-Powered <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-purple-500">Deepfake Detection</span>
        </h1>
        <p className="text-xs text-slate-500 mt-0.5">Analyze faces for REAL vs FAKE using advanced AI</p>
      </div>

      <div className="flex items-center gap-3">
        {/* Search */}
        <div className="flex items-center gap-2 glass rounded-xl px-3 py-2 text-sm text-slate-400 min-w-[200px]">
          <Search size={14} />
          <span>Search or upload...</span>
          <kbd className="ml-auto text-xs bg-white/5 px-1.5 py-0.5 rounded text-slate-500">⌘K</kbd>
        </div>

        {/* Model badge */}
        <div className="flex items-center gap-2 glass rounded-xl px-3 py-2">
          <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
          <div>
            <div className="text-xs font-semibold text-white">Model Active</div>
            <div className="text-xs text-slate-500">v2.1.0</div>
          </div>
        </div>

        {/* Dark toggle */}
        <button onClick={() => setDark(!dark)}
          className="glass p-2 rounded-xl text-slate-400 hover:text-cyan-400 transition-colors">
          {dark ? <Sun size={16}/> : <Moon size={16}/>}
        </button>

        {/* Bell */}
        <button className="glass p-2 rounded-xl text-slate-400 hover:text-cyan-400 transition-colors relative">
          <Bell size={16}/>
          <span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 bg-cyan-400 rounded-full"/>
        </button>

        {/* Avatar */}
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-cyan-400 to-purple-600 flex items-center justify-center text-xs font-bold text-white cursor-pointer">
          JD
        </div>
      </div>
    </header>
  )
}
