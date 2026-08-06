import { createContext, useContext, useEffect, useState } from 'react'
import { api } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('schemefinder-token'))
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(Boolean(token))

  useEffect(() => {
    if (!token) { setLoading(false); return }
    api.profile(token).then(setUser).catch(() => { localStorage.removeItem('schemefinder-token'); setToken(null) }).finally(() => setLoading(false))
  }, [token])

  const authenticate = ({ token: nextToken, user: nextUser }) => { localStorage.setItem('schemefinder-token', nextToken); setToken(nextToken); setUser(nextUser) }
  const logout = () => { localStorage.removeItem('schemefinder-token'); setToken(null); setUser(null) }
  return <AuthContext.Provider value={{ token, user, setUser, loading, authenticate, logout }}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
