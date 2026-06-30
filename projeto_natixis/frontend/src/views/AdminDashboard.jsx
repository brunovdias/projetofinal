import { useEffect, useState } from 'react'
import { api } from '../api.js'

const PROCESS_STEPS = [
  { key: 'initialization', label: 'Initialization' },
  { key: 'accounts_created', label: 'Accounts Created' },
  { key: 'completed', label: 'Onboarding Complete' },
]

function StatusPill({ status }) {
  const normalized = (status || 'pending').toLowerCase()
  const label = normalized.replace(/_/g, ' ')
  return <span className={`pill pill-${normalized}`}>{label}</span>
}

function Stepper({ current }) {
  const currentIndex = PROCESS_STEPS.findIndex((s) => s.key === current)
  return (
    <div style={{ display: 'flex', gap: 8, marginBottom: 4 }}>
      {PROCESS_STEPS.map((step, i) => (
        <span
          key={step.key}
          className={`pill ${i <= currentIndex ? 'pill-completed' : 'pill-pending'}`}
        >
          {step.label}
        </span>
      ))}
    </div>
  )
}

export default function AdminDashboard({ token, isAdmin }) {
  const [processes, setProcesses] = useState([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  async function load() {
    setError('')
    try {
      const data = isAdmin
        ? await api.listAdminProcesses(token)
        : await api.listProcesses(token)
      setProcesses(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function handleStatusChange(idPedido, newStatus) {
    try {
      await api.updateProcessStatus(token, idPedido, newStatus)
      load()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="main">
      <div className="page-eyebrow">{isAdmin ? 'Admin view' : 'Overview'}</div>
      <h1 className="page-title">Process Status</h1>

      {error && <div className="error-banner">{error}</div>}

      {loading && <div className="empty-state">Loading manifests…</div>}

      {!loading && processes.length === 0 && (
        <div className="empty-state">No onboarding processes yet. Create one to get started.</div>
      )}

      {processes.map((p) => (
        <div className="manifest-card" key={p.id_pedido}>
          <div className="manifest-header">
            <div style={{ display: 'flex', alignItems: 'center' }}>
              <span className="manifest-id">#{String(p.id_pedido).padStart(4, '0')}</span>
              <div>
                <div className="manifest-name">{p.colaborador?.nome || 'Unnamed'}</div>
                <div className="manifest-role">
                  {p.colaborador?.funcao || '—'} ·{' '}
                  <span className={`priority-${p.prioridade}`}>{p.prioridade} priority</span>
                  {' · '}
                  {p.data_entrada}
                </div>
              </div>
            </div>
            <StatusPill status={p.estado_processo} />
          </div>

          <div style={{ padding: '14px 20px 0' }}>
            <Stepper current={p.estado_processo} />
          </div>

          <div className="manifest-body">
            <div>
              <div className="manifest-section-title">Hardware / Software</div>
              {(!p.materiais || p.materiais.length === 0) && (
                <div className="empty-state">Nothing allocated yet.</div>
              )}
              {p.materiais?.map((m) => (
                <div className="manifest-row" key={m.id_serie}>
                  <div>
                    <div className="manifest-row-label">{m.descricao}</div>
                    <div className="manifest-row-sub">{m.categoria}</div>
                  </div>
                  <StatusPill status={m.estado_stock} />
                </div>
              ))}
            </div>

            <div>
              <div className="manifest-section-title">Accounts</div>
              {(!p.contas || p.contas.length === 0) && (
                <div className="empty-state">No accounts created yet.</div>
              )}
              {p.contas?.map((c) => (
                <div className="manifest-row" key={c.id_conta}>
                  <div>
                    <div className="manifest-row-label">{c.plataforma}</div>
                    <div className="manifest-row-sub">{c.username}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {isAdmin && (
            <div className="status-select" style={{ margin: '0 20px 16px' }}>
              <label htmlFor={`status-${p.id_pedido}`} style={{ color: 'var(--slate)' }}>
                Update process status:
              </label>
              <select
                id={`status-${p.id_pedido}`}
                value={p.estado_processo}
                onChange={(e) => handleStatusChange(p.id_pedido, e.target.value)}
              >
                {PROCESS_STEPS.map((s) => (
                  <option key={s.key} value={s.key}>
                    {s.label}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
