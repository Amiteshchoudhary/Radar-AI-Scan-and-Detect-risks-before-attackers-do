import { Link, useLocation, useNavigate } from 'react-router-dom'

export default function Navbar() {
  const location = useLocation()
  const navigate = useNavigate()
  const token = localStorage.getItem('token')

  function logout() {
    localStorage.removeItem('token')
    navigate('/login')
  }

  return (
    <header className="border-b border-white/5 bg-zinc-950/70 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4">
        <div className="flex items-center gap-3">
          <div className="h-9 w-9 rounded-lg bg-gradient-to-br from-cyan-500/30 to-violet-500/30 border border-white/10" />
          <div className="leading-tight">
            <div className="text-sm text-cyan-300">AI Security Scanner</div>
            <div className="text-xs text-zinc-400">SaaS vulnerability insights</div>
          </div>
        </div>

        <nav className="hidden items-center gap-5 md:flex">
          <Link className={location.pathname === '/' ? 'text-cyan-300' : 'text-zinc-300 hover:text-white'} to="/">
            Home
          </Link>
          {token ? (
            <>
              <Link
                className={location.pathname.startsWith('/dashboard') ? 'text-cyan-300' : 'text-zinc-300 hover:text-white'}
                to="/dashboard"
              >
                Dashboard
              </Link>
              <Link
                className={location.pathname.startsWith('/scanner') ? 'text-cyan-300' : 'text-zinc-300 hover:text-white'}
                to="/scanner"
              >
                Scan
              </Link>
              <button
                onClick={logout}
                className="text-zinc-300 hover:text-white border border-white/10 rounded-lg px-3 py-1"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link
                className={location.pathname.startsWith('/login') ? 'text-cyan-300' : 'text-zinc-300 hover:text-white'}
                to="/login"
              >
                Login
              </Link>
              <Link
                className={location.pathname.startsWith('/register') ? 'text-cyan-300' : 'text-zinc-300 hover:text-white'}
                to="/register"
              >
                Register
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  )
}

