import { motion } from 'framer-motion'
import { LineChart, Line, PieChart, Pie, Cell, Tooltip, ResponsiveContainer, XAxis, YAxis } from 'recharts'

const lineData = [
  {day:'Mon',real:12,fake:5},{day:'Tue',real:18,fake:8},{day:'Wed',real:15,fake:12},
  {day:'Thu',real:22,fake:7},{day:'Fri',real:28,fake:15},{day:'Sat',real:20,fake:10},{day:'Sun',real:25,fake:9},
]

function StatCard({ label, value, sub, color, delay }) {
  return (
    <motion.div initial={{opacity:0,y:20}} animate={{opacity:1,y:0}} transition={{delay}}
      className="glass rounded-2xl p-5 hover:scale-[1.02] transition-transform cursor-default">
      <p className="text-xs text-slate-500 uppercase tracking-widest mb-1">{label}</p>
      <p className={`text-2xl font-bold ${color}`}>{value}</p>
      {sub && <p className="text-xs text-slate-500 mt-1">{sub}</p>}
    </motion.div>
  )
}

export default function Analytics({ stats }) {
  const { total=0, real=0, fake=0 } = stats
  const pieData = [
    { name:'Real', value: real || 1 },
    { name:'Fake', value: fake || 1 },
  ]

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-bold text-white flex items-center gap-2">
        <span className="text-purple-400">📊</span> Detection Analytics
      </h2>

      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Analyses" value={total.toLocaleString()} sub="This session" color="text-white" delay={0}/>
        <StatCard label="Accuracy Rate"  value="94.7%" sub="↓ Excellent" color="text-cyan-400" delay={.1}/>
        <StatCard label="Real Faces"     value={real} sub={total ? `${(real/total*100).toFixed(1)}%` : '—'} color="text-green-400" delay={.2}/>
        <StatCard label="Fake Faces"     value={fake} sub={total ? `${(fake/total*100).toFixed(1)}%` : '—'} color="text-red-400" delay={.3}/>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Line chart */}
        <div className="glass rounded-2xl p-5 lg:col-span-2">
          <p className="text-sm font-semibold text-white mb-4">Recent Predictions (7 days)</p>
          <ResponsiveContainer width="100%" height={180}>
            <LineChart data={lineData}>
              <XAxis dataKey="day" tick={{fill:'#64748b',fontSize:11}} axisLine={false} tickLine={false}/>
              <YAxis tick={{fill:'#64748b',fontSize:11}} axisLine={false} tickLine={false}/>
              <Tooltip contentStyle={{background:'#0f172a',border:'1px solid #1e293b',borderRadius:8,fontSize:12}}/>
              <Line type="monotone" dataKey="real" stroke="#22C55E" strokeWidth={2} dot={{fill:'#22C55E',r:3}}/>
              <Line type="monotone" dataKey="fake" stroke="#EF4444" strokeWidth={2} dot={{fill:'#EF4444',r:3}}/>
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Pie chart */}
        <div className="glass rounded-2xl p-5 flex flex-col items-center justify-center">
          <p className="text-sm font-semibold text-white mb-4">Real vs Fake</p>
          <ResponsiveContainer width="100%" height={160}>
            <PieChart>
              <Pie data={pieData} cx="50%" cy="50%" innerRadius={45} outerRadius={70}
                dataKey="value" paddingAngle={3}>
                <Cell fill="#22C55E"/>
                <Cell fill="#EF4444"/>
              </Pie>
              <Tooltip contentStyle={{background:'#0f172a',border:'1px solid #1e293b',borderRadius:8,fontSize:12}}/>
            </PieChart>
          </ResponsiveContainer>
          <div className="flex gap-4 text-xs">
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-green-400 inline-block"/>Real</span>
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-red-400 inline-block"/>Fake</span>
          </div>
        </div>
      </div>
    </div>
  )
}
