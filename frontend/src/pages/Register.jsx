import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { register } from '../services/api.jsx'
import { motion } from 'framer-motion'

export default function Register() {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  async function onSubmit(e) {
    e.preventDefault()
    setError('')

    // Client-side validation to avoid 422s and confusing backend errors.
    if (!name.trim() || name.trim().length < 2) {
      setError('Name must be at least 2 characters.')
      return
    }
    if (!email.trim()) {
      setError('Email is required.')
      return
    }
    if (!password || password.length < 8) {
      setError('Password must be at least 8 characters.')
      return
    }

    setLoading(true)
    try {
      const res = await register({ name, email, password })
      localStorage.setItem('token', res.access_token)
      navigate('/dashboard')
    } catch (err) {
      // axios error normalization
      const status = err?.response?.status
      const detail = err?.response?.data?.detail

      if (status === 409) {
        setError(detail || 'Email already registered. Try logging in.')
      } else if (status === 422) {
        setError(detail || 'Invalid input. Please check your details.')
      } else {
        setError(detail || err?.message || 'Registration failed. Please try again.')
      }

      // Network error (no response)
      if (!err?.response) {
        const apiUrl = import.meta.env.VITE_API_URL || '(missing VITE_API_URL)'
        setError(`Network error: could not reach the server (${apiUrl}). Make sure backend is running and VITE_API_URL is correct.`)
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="mx-auto mt-10 max-w-md">
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6">
        <h2 className="text-xl font-semibold">Create account</h2>
        {error ? <div className="mt-3 rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-200">{error}</div> : null}

        <form className="mt-5 flex flex-col gap-3" onSubmit={onSubmit}>
          <label className="text-sm text-zinc-300">
            Name
            <input
              className="mt-1 w-full rounded-lg border border-white/10 bg-zinc-900/40 px-3 py-2 outline-none focus:border-cyan-400/30"
              value={name}
              onChange={(e) => setName(e.target.value)}
              type="text"
              required
            />
          </label>
          <label className="text-sm text-zinc-300">
            Email
            <input
              className="mt-1 w-full rounded-lg border border-white/10 bg-zinc-900/40 px-3 py-2 outline-none focus:border-cyan-400/30"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              type="email"
              required
            />
          </label>
          <label className="text-sm text-zinc-300">
            Password
            <input
              className="mt-1 w-full rounded-lg border border-white/10 bg-zinc-900/40 px-3 py-2 outline-none focus:border-cyan-400/30"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              type="password"
              required
            />
          </label>

          <button
            disabled={loading}
            className="mt-2 rounded-lg bg-cyan-500/20 px-4 py-2 text-cyan-200 hover:bg-cyan-500/30 disabled:opacity-50"
          >
            {loading ? 'Creating...' : 'Register'}
          </button>
        </form>
      </div>
    </motion.div>
  )
}

