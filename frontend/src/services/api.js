const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

export class ApiError extends Error { constructor(message, status, errors = []) { super(message); this.status = status; this.errors = errors } }

async function request(path, { method = 'GET', body, token } = {}) {
  try {
    const response = await fetch(`${API_URL}${path}`, { method, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) }, body: body ? JSON.stringify(body) : undefined })
    const data = await response.json().catch(() => ({}))
    if (!response.ok) throw new ApiError(data.detail || 'We could not complete that request.', response.status, data.errors || [])
    return data
  } catch (error) {
    if (error instanceof ApiError) throw error
    throw new ApiError('Unable to reach SchemeFinder. Check that the backend is running.', 503)
  }
}

export const api = {
  register: (phone) => request('/auth/register', { method: 'POST', body: { phone } }),
  verifyOtp: (payload) => request('/auth/verify-otp', { method: 'POST', body: payload }),
  login: (payload) => request('/auth/login', { method: 'POST', body: payload }),
  profile: (token) => request('/user/profile', { token }),
  updateProfile: (token, payload) => request('/user/profile', { method: 'PUT', token, body: payload }),
  allSchemes: () => request('/schemes/all?limit=50'),
  eligibleSchemes: (token) => request('/schemes/eligible?limit=50', { token }),
  scheme: (id) => request(`/schemes/${id}`),
  toggleSaved: (token, scheme_id) => request('/user/saved-schemes', { method: 'POST', token, body: { scheme_id } }),
  savedSchemes: (token) => request('/user/saved-schemes', { token }),
  setSavedStatus: (token, schemeId, application_status) => request(`/user/saved-schemes/${schemeId}`, { method: 'PUT', token, body: { application_status } }),
  chat: (token, message) => request('/chat', { method: 'POST', token, body: { message } })
}
