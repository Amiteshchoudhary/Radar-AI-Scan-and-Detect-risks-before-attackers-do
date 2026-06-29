import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchHistory } from '../services/api.jsx'

export default function History() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let mounted = true
    ;(async () => {
      try {
        const h = await fetchHistory()
        if (mounted) setItems(h)
      } finally {
        if (mounted) setLoading(false)
      }
    })()
    return () => {
      mounted = false
    }
  }, [])

  return (
    <div className="mt-6">
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <h2 className="text-xl font-semibold">History</h2>
        {loading ? (
          <div className="mt-4 text-sm text-zinc-400">Loading...</div>
        ) : items.length === 0 ? (
          <div className="mt-4 text-sm text-zinc-400">No scans yet.</div>
        ) : (
          <div className="mt-4 overflow-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="text-zinc-400 border-b border-white/10">
                  <th className="py-2 pr-4">URL</th>
                  <th className="py-2 pr-4">Date</th>
                  <th className="py-2 pr-4">Score</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody>
                {items.map((it) => (
                  <tr key={it.id} className="border-b border-white/5">
                    <td className="py-3 pr-4">
                      <Link className="text-cyan-300 hover:text-white" to={`/report/${it.id}`}>
                        {it.url}
                      </Link>
                    </td>
                    <td className="py-3 pr-4 text-zinc-300">{it.date}</td>
                    <td className="py-3 pr-4 text-zinc-300">{it.score}</td>
                    <td className="py-3 text-zinc-300">{it.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}

