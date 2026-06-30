import { useState } from 'react'
import { api } from '../api.js'

const CATEGORIES = ['hardware', 'software']

export default function InsertingData({ token }) {
  const [form, setForm] = useState({ id_pedido: '', categoria: 'hardware', descricao: '' })
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [loading, setLoading] = useState(false)

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setSuccess('')
    setLoading(true)
    try {
      const payload = { ...form, id_pedido: Number(form.id_pedido) }
      const item = await api.insertMaterial(token, payload)
      setSuccess(`Added "${item.descricao}" to manifest #${item.id_pedido}.`)
      setForm({ id_pedido: form.id_pedido, categoria: 'hardware', descricao: '' })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="main">
      <div className="page-eyebrow">Provisioning</div>
      <h1 className="page-title">Inserting Data</h1>

      {error && <div className="error-banner">{error}</div>}
      {success && <div className="success-banner">{success}</div>}

      <div className="card">
        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="field">
              <label htmlFor="id_pedido">Process ID</label>
              <input
                id="id_pedido"
                type="number"
                min="1"
                value={form.id_pedido}
                onChange={(e) => update('id_pedido', e.target.value)}
                placeholder="e.g. 3"
                required
              />
            </div>
            <div className="field">
              <label htmlFor="categoria">Category</label>
              <select
                id="categoria"
                value={form.categoria}
                onChange={(e) => update('categoria', e.target.value)}
              >
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>
                    {c.charAt(0).toUpperCase() + c.slice(1)}
                  </option>
                ))}
              </select>
            </div>
            <div className="field full">
              <label htmlFor="descricao">Description</label>
              <textarea
                id="descricao"
                rows={3}
                value={form.descricao}
                onChange={(e) => update('descricao', e.target.value)}
                placeholder="e.g. Laptop - Dell Latitude 7440"
                required
              />
            </div>
          </div>
          <button className="btn-primary" type="submit" disabled={loading}>
            {loading ? 'Submitting…' : 'Submit'}
          </button>
        </form>
      </div>
    </div>
  )
}
