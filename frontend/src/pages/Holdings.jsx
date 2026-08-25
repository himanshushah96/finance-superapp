import { useEffect, useState } from 'react'
import api from '../api/client'
import AddHoldingModal from '../components/AddHoldingModal'
import { fmtMoney, fmtPct } from '../utils/format'

export default function Holdings() {
  const [holdings, setHoldings] = useState([])
  const [members, setMembers] = useState([])
  const [memberFilter, setMemberFilter] = useState('all')
  const [showModal, setShowModal] = useState(false)
  const [loading, setLoading] = useState(true)

  const load = async () => {
    const [h, m] = await Promise.all([api.get('/holdings'), api.get('/family-members')])
    setHoldings(h.data)
    setMembers(m.data)
    setLoading(false)
  }

  useEffect(() => {
    load()
  }, [])

  const removeHolding = async (id) => {
    if (!confirm('Delete this holding?')) return
    await api.delete(`/holdings/${id}`)
    load()
  }

  const memberName = (id) => members.find((m) => m.id === id)?.name || '—'

  const filtered = memberFilter === 'all' ? holdings : holdings.filter((h) => h.family_member_id === memberFilter)

  if (loading) return <div className="center-screen">Loading…</div>

  return (
    <div>
      <header className="page-header">
        <div>
          <h1>Holdings</h1>
          <p className="page-subtitle">Every asset across your household, in one table.</p>
        </div>
        <button className="btn-primary" onClick={() => setShowModal(true)}>+ Add holding</button>
      </header>

      <div className="filter-row">
        <button className={memberFilter === 'all' ? 'chip active' : 'chip'} onClick={() => setMemberFilter('all')}>All</button>
        {members.map((m) => (
          <button key={m.id} className={memberFilter === m.id ? 'chip active' : 'chip'} onClick={() => setMemberFilter(m.id)}>
            {m.name}
          </button>
        ))}
      </div>

      <div className="card">
        <table className="data-table">
          <thead>
            <tr>
              <th>Asset</th>
              <th>Owner</th>
              <th>Type</th>
              <th>Qty</th>
              <th>Price</th>
              <th>Value</th>
              <th>Gain/Loss</th>
              <th>Account</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {filtered.length === 0 && (
              <tr><td colSpan={9} className="empty-row">No holdings yet — add your first asset above.</td></tr>
            )}
            {filtered.map((h) => (
              <tr key={h.id}>
                <td>
                  <div className="asset-cell">
                    <strong>{h.asset.symbol}</strong>
                    <span>{h.asset.name}</span>
                  </div>
                </td>
                <td>{memberName(h.family_member_id)}</td>
                <td><span className="tag">{h.asset.asset_type.replace('_', ' ')}</span></td>
                <td>{h.quantity.toLocaleString()}</td>
                <td>{h.current_price != null ? fmtMoney(h.current_price) : '—'}</td>
                <td className="value-cell">{h.current_value != null ? fmtMoney(h.current_value) : '—'}</td>
                <td className={h.gain_loss > 0 ? 'gain' : h.gain_loss < 0 ? 'loss' : ''}>
                  {h.gain_loss != null ? `${fmtMoney(h.gain_loss)} (${fmtPct(h.gain_loss_pct)})` : '—'}
                </td>
                <td>{h.account_name || '—'}</td>
                <td>
                  <button className="btn-icon" onClick={() => removeHolding(h.id)}>🗑</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showModal && (
        <AddHoldingModal
          members={members}
          onClose={() => setShowModal(false)}
          onAdded={() => {
            setShowModal(false)
            load()
          }}
        />
      )}
    </div>
  )
}
