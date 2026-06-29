export default function SecurityScore({ score }) {
  const level = score <= 30 ? 'LOW' : score <= 70 ? 'MEDIUM' : 'HIGH'
  const color = score <= 30 ? 'text-emerald-300' : score <= 70 ? 'text-amber-300' : 'text-rose-300'

  return (
    <div className="rounded-xl border border-white/10 bg-white/5 p-5">
      <div className="text-xs text-zinc-400">Security Score</div>
      <div className="mt-2 flex items-end gap-3">
        <div className={`text-4xl font-semibold ${color}`}>{score}/100</div>
        <div className={`pb-1 text-sm font-medium ${color}`}>Risk: {level}</div>
      </div>
    </div>
  )
}

