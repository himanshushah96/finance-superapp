import { useEffect, useState } from 'react'
import {
  PieChart, Pie, Cell, ResponsiveContainer, Tooltip,
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
} from 'recharts'
import api from '../api/client'
import { fmtMoney, fmtPct } from '../utils/format'

const COLORS = ['#6366f1', '#22c55e', '#f59e0b', '#ec4899', '#06b6d4', '#a855f7', '#ef4444', '#84cc16']

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)

  const load = async (refresh = false) => {
    if (refresh) setRefreshing(true)
    const { data } = await api.get('/portfolio/summary', { params: { refresh } })
    setSummary(data)
    setLoading(false)
    setRefreshing(false)
  }

  useEffect(() => {
    load()
  }, [])

  if (loading) return <div className="center-screen">Loading…</div>

  const hasHoldings = summary.holdings.length > 0

  return (
    <div>
      <header className="page-header">
        <div>
          <h1>Family Net Worth</h1>
          <p className="page-subtitle">
            {summary.priced_as_of ? `Prices as of ${new Date(summary.priced_as_of).toLocaleString()}` : 'Add holdings to see live pricing'}
          </p>
        </div>
        <button className="btn-primary" onClick={() => load(true)} disabled={refreshing}>
          {refreshing ? 'Refreshing…' : '↻ Refresh prices'}
        </button>
      </header>

      <div className="stat-grid">
        <div className="stat-card highlight">
          <div className="stat-label">Total Net Worth</div>
          <div className="stat-value">{fmtMoney(summary.total_net_worth, summary.base_currency)}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Total Cost Basis</div>
          <div className="stat-value">{fmtMoney(summary.total_cost_basis, summary.base_currency)}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Total Gain / Loss</div>
          <div className={`stat-value ${summary.total_gain_loss > 0 ? 'gain' : summary.total_gain_loss < 0 ? 'loss' : ''}`}>
            {fmtMoney(summary.total_gain_loss, summary.base_currency)} ({fmtPct(summary.total_gain_loss_pct)})
          </div>
        </div>
      </div>

      {!hasHoldings ? (
        <div className="card empty-state">
          <h3>No holdings yet</h3>
          <p>Head to the Holdings page to add your first stock, cash account, or property.</p>
        </div>
      ) : (
        <div className="chart-grid">
          <div className="card">
            <h3>By Family Member</h3>
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie
                  data={summary.by_member}
                  dataKey="total_value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={90}
                  label={(entry) => `${entry.name}: ${fmtMoney(entry.total_value)}`}
                >
                  {summary.by_member.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(v) => fmtMoney(v)} />
              </PieChart>
            </ResponsiveContainer>
          </div>

          <div className="card">
            <h3>By Asset Type</h3>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={summary.by_asset_type}>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2f3d" />
                <XAxis dataKey="asset_type" stroke="#9ca3af" fontSize={12} />
                <YAxis stroke="#9ca3af" fontSize={12} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
                <Tooltip formatter={(v) => fmtMoney(v)} />
                <Bar dataKey="total_value" fill="#6366f1" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {hasHoldings && (
        <div className="card">
          <h3>Household Breakdown</h3>
          <table className="data-table">
            <thead>
              <tr><th>Member</th><th>Holdings</th><th>Value</th><th>% of Net Worth</th></tr>
            </thead>
            <tbody>
              {summary.by_member.map((m) => (
                <tr key={m.family_member_id}>
                  <td>{m.name}</td>
                  <td>{m.holdings_count}</td>
                  <td className="value-cell">{fmtMoney(m.total_value)}</td>
                  <td>{summary.total_net_worth ? fmtPct(Math.round((m.total_value / summary.total_net_worth) * 1000) / 10) : '0%'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
