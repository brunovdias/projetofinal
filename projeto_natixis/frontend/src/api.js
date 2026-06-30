const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

async function request(path, { method = 'GET', body, token } = {}) {
  const headers = { 'Content-Type': 'application/json' }
  if (token) headers['Authorization'] = `Bearer ${token}`

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })

  if (!res.ok) {
    let detail = `Request failed (${res.status})`
    try {
      const data = await res.json()
      detail = data.detail || detail
    } catch {
      // ignore parse failure, keep generic message
    }
    throw new Error(detail)
  }

  if (res.status === 204) return null
  return res.json()
}

export const api = {
  login: (username, password) =>
    request('/auth/login', { method: 'POST', body: { username, password } }),

  me: (token) => request('/auth/me', { token }),

  listProcesses: (token) => request('/processes', { token }),

  createProcess: (token, payload) =>
    request('/processes', { method: 'POST', body: payload, token }),

  insertMaterial: (token, payload) =>
    request('/materials', { method: 'POST', body: payload, token }),

  updateMaterialStatus: (token, idSerie, estado_stock) =>
    request(`/materials/${idSerie}`, {
      method: 'PATCH',
      body: { estado_stock },
      token,
    }),

  insertAccount: (token, payload) =>
    request('/accounts', { method: 'POST', body: payload, token }),

  listAdminProcesses: (token) => request('/admin/processes', { token }),

  updateProcessStatus: (token, idPedido, estado_processo) =>
    request(`/admin/processes/${idPedido}/status`, {
      method: 'PATCH',
      body: { estado_processo },
      token,
    }),
}
