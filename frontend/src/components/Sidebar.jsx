import { Link, useLocation } from 'react-router-dom'

export default function Sidebar() {
  const location = useLocation()

  const items = [
    { to: '/dashboard', label: 'Dashboard' },
    { to: '/scanner', label: 'Scanner' },
    { to: '/history', label: 'History' },
  ]

  return (
    <aside className="rounded-xl border border-white/10 bg-white/5 p-4">
      <div className="text-xs text-zinc-400 mb-3">Navigation</div>
      <div className="flex flex-col gap-2">
        {items.map((it) => (
          <Link
            key={it.to}
            to={it.to}
            className={
              location.pathname === it.to
                ? 'px-3 py-2 rounded-lg bg-cyan-500/15 text-cyan-200 border border-cyan-500/20'
                : 'px-3 py-2 rounded-lg text-zinc-200 hover:text-white hover:bg-white/5'
            }
          >
            {it.label}
          </Link>
        ))}
      </div>
    </aside>
  )
}

