import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../AuthContext'

export default function Layout() {
  const { user, logout } = useAuth()

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark">💰</span>
          <span className="brand-name">Finance Super App</span>
        </div>
        <nav className="nav-links">
          <NavLink to="/" end className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
            Dashboard
          </NavLink>
          <NavLink to="/holdings" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
            Holdings
          </NavLink>
          <NavLink to="/family" className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}>
            Family
          </NavLink>
        </nav>
        <div className="sidebar-footer">
          <div className="user-chip">{user?.full_name}</div>
          <button className="btn-ghost" onClick={logout}>Log out</button>
        </div>
      </aside>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  )
}
