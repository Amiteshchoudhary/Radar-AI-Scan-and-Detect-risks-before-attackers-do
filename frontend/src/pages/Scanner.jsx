import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { scanWebsite } from '../services/api.jsx'
import Loader from '../components/Loader.jsx'
import VulnerabilityCard from '../components/VulnerabilityCard.jsx'

const steps = ['Scanning...', 'Checking headers...', 'Testing vulnerabilities...', 'Generating report...']

export default function Scanner() {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [stepIndex, setStepIndex] = useState(0)
  const [error, setError] = useState('')
  const [lastScan, setLastScan] = useState(null)
  const navigate = useNavigate()

  async function onSubmit(e) {
    e.preventDefault()
    setError('')
    setLastScan(null)
    setLoading(true)
    setStepIndex(0)

    try {
      // show staged animation regardless of backend speed
      const timer = setInterval(() => {
        setStepIndex((i) => (i + 1) % steps.length)
      }, 800)

      const res = await scanWebsite(url)
      clearInterval(timer)
      setStepIndex(steps.length - 1)

      setLastScan(res)
      navigate(`/report/${res.id}`)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Scan failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mt-6">
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <h2 className="text-xl font-semibold">Scan website</h2>
        <p className="mt-1 text-sm text-zinc-400">Enter a domain or full URL to analyze for common vulnerabilities.</p>

        {error ? (
          <div className="mt-4 rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-200">
            {error}
          </div>
        ) : null}

        <form onSubmit={onSubmit} className="mt-5 flex flex-col gap-3 sm:flex-row">
          <input
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://example.com"
            className="w-full flex-1 rounded-lg border border-white/10 bg-zinc-900/40 px-4 py-3 outline-none focus:border-cyan-400/30"
            required
          />
          <button
            disabled={loading}
            className="rounded-lg bg-cyan-500/20 px-5 py-3 text-cyan-200 hover:bg-cyan-500/30 disabled:opacity-50"
          >
            {loading ? 'Scanning...' : 'SCAN WEBSITE'}
          </button>
        </form>

        {loading ? (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mt-6 rounded-xl border border-white/10 bg-zinc-950/30 p-4">
            <Loader text={steps[stepIndex]} />
          </motion.div>
        ) : null}

        {lastScan ? (
          <div className="mt-6">
            <div className="text-sm text-zinc-400">Latest scan vulnerabilities</div>
            <div className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-2">
              {(lastScan.vulnerabilities || []).map((v, idx) => (
                <VulnerabilityCard key={`${v.type}-${idx}`} v={v} />
              ))}
            </div>
          </div>
        ) : null}
      </div>
    </div>
  )
}

