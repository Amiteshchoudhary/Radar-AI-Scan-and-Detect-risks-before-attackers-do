import { Link } from 'react-router-dom'

export default function Home() {
  return (
    <div className="mt-12">
      <div className="mx-auto max-w-3xl text-center">
        <div className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-4 py-2 text-cyan-200">
          <span className="h-2 w-2 rounded-full bg-cyan-400" />
          AI Powered Cyber Security Scanner
        </div>
        <h1 className="mt-6 text-4xl font-semibold tracking-tight sm:text-5xl">
          AI Powered Cyber Security Scanner
        </h1>
        <p className="mt-4 text-zinc-300">
          Scan a website for common weaknesses like SQL Injection, reflected XSS, and
          missing security headers—then generate a report with a security score.
        </p>

        <div className="mt-8 flex justify-center gap-4">
          <Link
            to="/scanner"
            className="rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-5 py-3 text-cyan-200 hover:bg-cyan-500/20"
          >
            Start Scan
          </Link>
          <Link
            to="/history"
            className="rounded-lg border border-white/10 bg-white/5 px-5 py-3 text-zinc-200 hover:bg-white/10"
          >
            View History
          </Link>
        </div>
      </div>
    </div>
  )
}

