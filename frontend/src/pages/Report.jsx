import { useEffect, useMemo, useState } from 'react'
import { useParams } from 'react-router-dom'
import { fetchReport } from '../services/api.jsx'
import SecurityScore from '../components/SecurityScore.jsx'
import VulnerabilityCard from '../components/VulnerabilityCard.jsx'

function downloadText(filename, content) {
  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
}

export default function Report() {
  const { id } = useParams()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let mounted = true
    ;(async () => {
      try {
        const res = await fetchReport(id)
        if (mounted) setData(res)
      } catch (e) {
        if (mounted) setError(e?.response?.data?.detail || 'Failed to load report')
      } finally {
        if (mounted) setLoading(false)
      }
    })()

    return () => {
      mounted = false
    }
  }, [id])

  const riskLevel = data?.risk_level || data?.riskLevel || ''

  const severityCounts = useMemo(() => {
    const out = { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0 }
    for (const v of data?.vulnerabilities || []) {
      const sev = (v.severity || '').toUpperCase()
      if (sev.includes('CRIT')) out.CRITICAL++
      else if (sev.includes('HIGH')) out.HIGH++
      else if (sev.includes('MED')) out.MEDIUM++
      else out.LOW++
    }
    return out
  }, [data])

  if (loading) return <div className="mt-6 text-sm text-zinc-400">Loading...</div>
  if (error) return <div className="mt-6 text-sm text-rose-200">{error}</div>
  if (!data) return <div className="mt-6 text-sm text-zinc-400">No report.</div>

  return (
    <div className="mt-6">
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
          <div>
            <div className="text-sm text-zinc-400">Risk level</div>
            <div className="mt-1 text-2xl font-semibold">{riskLevel}</div>
            <div className="mt-1 text-sm text-zinc-300">Target: {data.target_url}</div>
          </div>
          <div className="w-full lg:w-72">
            <SecurityScore score={data.security_score ?? 0} />
          </div>
        </div>

        <div className="mt-5 flex flex-wrap gap-3">
          <div className="rounded-xl border border-white/10 bg-white/5 px-4 py-3">
            <div className="text-xs text-zinc-400">Critical</div>
            <div className="mt-1 text-lg font-semibold">{severityCounts.CRITICAL}</div>
          </div>
          <div className="rounded-xl border border-white/10 bg-white/5 px-4 py-3">
            <div className="text-xs text-zinc-400">High</div>
            <div className="mt-1 text-lg font-semibold">{severityCounts.HIGH}</div>
          </div>
          <div className="rounded-xl border border-white/10 bg-white/5 px-4 py-3">
            <div className="text-xs text-zinc-400">Medium</div>
            <div className="mt-1 text-lg font-semibold">{severityCounts.MEDIUM}</div>
          </div>
          <div className="rounded-xl border border-white/10 bg-white/5 px-4 py-3">
            <div className="text-xs text-zinc-400">Low</div>
            <div className="mt-1 text-lg font-semibold">{severityCounts.LOW}</div>
          </div>
        </div>

        <div className="mt-6">
          <div className="text-sm text-zinc-400">Vulnerabilities</div>
          <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2">
            {(data.vulnerabilities || []).map((v, idx) => (
              <VulnerabilityCard key={`${v.type}-${idx}`} v={v} />
            ))}
          </div>
        </div>

        <div className="mt-6 grid grid-cols-1 gap-4 lg:grid-cols-2">
          <div className="rounded-xl border border-white/10 bg-white/5 p-4">
            <div className="text-sm text-zinc-400">Impact</div>
            <pre className="mt-2 whitespace-pre-wrap text-sm text-zinc-200">{data.impact}</pre>
          </div>
          <div className="rounded-xl border border-white/10 bg-white/5 p-4">
            <div className="text-sm text-zinc-400">Fix recommendation</div>
            <pre className="mt-2 whitespace-pre-wrap text-sm text-zinc-200">{data.fix_recommendation}</pre>
          </div>
        </div>

        <div className="mt-6 flex flex-col sm:flex-row gap-3 sm:items-center sm:justify-between">
          <div className="text-sm text-zinc-400">AI Report (Markdown)</div>
          <button
            className="rounded-lg border border-white/10 bg-white/5 px-4 py-2 text-zinc-200 hover:bg-white/10"
            onClick={() => downloadText(`security-report-${data.id}.md`, data.report_markdown || '')}
          >
            Download PDF
          </button>
        </div>

        {/* Render as plain text; avoids HTML injection issues */}
        <div className="mt-3 rounded-xl border border-white/10 bg-zinc-950/30 p-4">
          <pre className="whitespace-pre-wrap text-xs text-zinc-200">{data.report_markdown}</pre>
        </div>
      </div>
    </div>
  )
}

