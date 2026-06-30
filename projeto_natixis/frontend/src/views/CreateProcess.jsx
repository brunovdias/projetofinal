import { useState } from 'react'
import { api } from '../api.js'

const PRIORITIES = ['low', 'normal', 'high']

export default function CreateProcess({ token }) {
  const [form, setForm] = useState({ nome: '', funcao: '', prioridade: 'normal', data_entrada: '' })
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
      const payload = { ...form, data_entrada: form.data_entrada || undefined }
      const pedido = await api.createProcess(token, payload)
      setSuccess(`Process created — manifest #${pedido.id_pedido} for ${form.nome}.`)
      setForm({ nome: '', funcao: '', prioridade: 'normal', data_entrada: '' })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="main">
      <div className="page-eyebrow">New entry</div>
      <h1 className="page-title">Create Process</h1>

      {error && <div className="error-banner">{error}</div>}
      {success && <div className="success-banner">{success}</div>}

      <div className="card">
        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="field full">
              <label htmlFor="nome">Name</label>
              <input
                id="nome"
                value={form.nome}
                onChange={(e) => update('nome', e.target.value)}
                placeholder="Full name of the new collaborator"
                required
              />
            </div>
            <div className="field">
              <label htmlFor="funcao">Company role</label>
              <input
                id="funcao"
                value={form.funcao}
                onChange={(e) => update('funcao', e.target.value)}
                placeholder="e.g. Software Engineer"
                required
              />
            </div>
            <div className="field">
              <label htmlFor="prioridade">Priority</label>
              <select
                id="prioridade"
                value={form.prioridade}
                onChange={(e) => update('prioridade', e.target.value)}
              >
                {PRIORITIES.map((p) => (
                  <option key={p} value={p}>
                    {p.charAt(0).toUpperCase() + p.slice(1)}
                  </option>
                ))}
              </select>
            </div>
            <div className="field">
              <label htmlFor="data_entrada">Onboarding date</label>
              <input
                id="data_entrada"
                type="date"
                value={form.data_entrada}
                onChange={(e) => update('data_entrada', e.target.value)}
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
