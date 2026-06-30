import { useState } from 'react'
import Login from './views/Login.jsx'
import CreateProcess from './views/CreateProcess.jsx'
import InsertingData from './views/InsertingData.jsx'
import AdminDashboard from './views/AdminDashboard.jsx'

const NAV_ITEMS = [
  { key: 'status', label: 'Process Status' },
  { key: 'create', label: 'Create Process' },
  { key: 'insert', label: 'Inserting Data' },
]

export default function App() {
  const [auth, setAuth] = useState(null) // { token, isAdmin, username }
  const [view, setView] = useState('status')

  function handleLogin({ token, isAdmin, username }) {
    setAuth({ token, isAdmin, username })
    setView('status')
  }

  function handleLogout() {
    setAuth(null)
  }

  if (!auth) {
    return <Login onLogin={handleLogin} />
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand">Manifest</div>
        <div className="sidebar-tagline">Onboarding control</div>
        <nav className="sidebar-nav">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.key}
              className={view === item.key ? 'active' : ''}
              onClick={() => setView(item.key)}
            >
              {item.label}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div>{auth.username}</div>
          <div>{auth.isAdmin ? 'Administrator' : 'Standard user'}</div>
          <button onClick={handleLogout}>Sign out</button>
        </div>
      </aside>

      {view === 'status' && <AdminDashboard token={auth.token} isAdmin={auth.isAdmin} />}
      {view === 'create' && <CreateProcess token={auth.token} />}
      {view === 'insert' && <InsertingData token={auth.token} />}
    </div>
  )
}
