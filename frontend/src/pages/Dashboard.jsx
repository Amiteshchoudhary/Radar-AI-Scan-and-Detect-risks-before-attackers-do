import { useEffect, useMemo, useState } from 'react'
import SecurityScore from '../components/SecurityScore.jsx'
import { fetchHistory } from '../services/api.jsx'
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  LineChart,
  Line,
} from 'recharts'

export default function Dashboard() {
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let mounted = true
    ;(async () => {
      try {
        const h = await fetchHistory()
        if (mounted) setHistory(h)
      } finally {
        if (mounted) setLoading(false)
      }
    })()
    return () => {
      mounted = false
    }
  }, [])

  const latest = history[0]

  const distribution = useMemo(() => {
    // derive pseudo distribution from vulnerabilities isn't available here.
    // We'll bucket scores as a proxy.
    const buckets = { critical: 0, high: 0, medium: 0, low: 0 }
    for (const s of history) {
      const sc = s.score
      if (sc >= 71) buckets.high++
      else if (sc >= 31) buckets.medium++
      else buckets.low++
    }
    buckets.critical = 0
    return [
      { name: 'Critical', value: buckets.critical },
      { name: 'High', value: buckets.high },
      { name: 'Medium', value: buckets.medium },
      { name: 'Low', value: buckets.low },
    ]
  }, [history])

  const riskGraph = useMemo(() => {
    return history.slice(0, 10).reverse().map((h) => ({ x: h.date.slice(0, 10), score: h.score }))
  }, [history])

  return (
    <div className="mt-2">
      <div className="flex flex-col gap-6 lg:flex-row">
        <div className="w-full lg:max-w-sm">
          <SecurityScore score={latest?.score ?? 0} />
          <div className="mt-4 grid grid-cols-2 gap-3">
            <div className="rounded-xl border border-white/10 bg-white/5 p-4">
              <div className="text-xs text-zinc-400">Critical</div>
              <div className="mt-2 text-2xl font-semibold">0</div>
            </div>
            <div className="rounded-xl border border-white/10 bg-white/5 p-4">
              <div className="text-xs text-zinc-400">High</div>
              <div className="mt-2 text-2xl font-semibold">{distribution.find((d) => d.name === 'High')?.value ?? 0}</div>
            </div>
            <div className="rounded-xl border border-white/10 bg-white/5 p-4">
              <div className="text-xs text-zinc-400">Medium</div>
              <div className="mt-2 text-2xl font-semibold">{distribution.find((d) => d.name === 'Medium')?.value ?? 0}</div>
            </div>
            <div className="rounded-xl border border-white/10 bg-white/5 p-4">
              <div className="text-xs text-zinc-400">Low</div>
              <div className="mt-2 text-2xl font-semibold">{distribution.find((d) => d.name === 'Low')?.value ?? 0}</div>
            </div>
          </div>
        </div>

        <div className="flex-1">
          <div className="rounded-xl border border-white/10 bg-white/5 p-4">
            <div className="text-sm text-zinc-300">Vulnerability distribution (score buckets)</div>
            <div className="mt-3 h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={distribution}>
                  <XAxis dataKey="name" stroke="#a1a1aa" />
                  <YAxis stroke="#a1a1aa" />
                  <Tooltip
                    contentStyle={{ background: '#18181b', border: '1px solid rgba(255,255,255,0.1)' }}
                    labelStyle={{ color: '#e4e4e7' }}
                  />
                  <Bar dataKey="value" fill="#22d3ee" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="mt-4 rounded-xl border border-white/10 bg-white/5 p-4">
            <div className="text-sm text-zinc-300">Risk graph</div>
            <div className="mt-3 h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={riskGraph}>
                  <XAxis dataKey="x" stroke="#a1a1aa" tick={{ fill: '#a1a1aa' }} />
                  <YAxis stroke="#a1a1aa" tick={{ fill: '#a1a1aa' }} />
                  <Tooltip
                    contentStyle={{ background: '#18181b', border: '1px solid rgba(255,255,255,0.1)' }}
                    labelStyle={{ color: '#e4e4e7' }}
                  />
                  <Line type="monotone" dataKey="score" stroke="#a78bfa" strokeWidth={3} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {loading ? <div className="mt-4 text-sm text-zinc-400">Loading...</div> : null}
        </div>
      </div>
    </div>
  )
}

