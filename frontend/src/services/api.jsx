import axios from 'axios'
import React from 'react'
import { Navigate } from 'react-router-dom'


const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers = config.headers || {}
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function RequireAuth({ children }) {
  const token = localStorage.getItem('token')
  if (!token) return <Navigate to="/login" replace />
  return children
}

export async function register({ name, email, password }) {
  const res = await api.post('/register', { name, email, password })
  return res.data
}

export async function login({ email, password }) {
  const res = await api.post('/login', { email, password })
  return res.data
}

export async function scanWebsite(target_url) {
  const res = await api.post('/scan', { target_url })
  return res.data
}

export async function fetchHistory() {
  const res = await api.get('/history')
  return res.data
}

export async function fetchReport(id) {
  const res = await api.get(`/report/${id}`)
  return res.data
}

