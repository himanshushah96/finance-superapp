import { useEffect, useState } from 'react'
import api from '../api/client'

export default function Family() {
  const [members, setMembers] = useState([])
  const [name, setName] = useState('')
  const [relationship, setRelationship] = useState('spouse')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const load = async () => {
    const { data } = await api.get('/family-members')
    setMembers(data)
    setLoading(false)
  }

  useEffect(() => {
    load()
  }, [])

  const addMember = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/family-members', { name, relationship_type: relationship })
      setName('')
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not add family member')
    }
  }

  const removeMember = async (id) => {
    if (!confirm('Remove this family member and all their holdings?')) return
    await api.delete(`/family-members/${id}`)
    load()
  }

  if (loading) return <div className="center-screen">Loading…</div>

  return (
    <div>
      <header className="page-header">
        <h1>Family</h1>
        <p className="page-subtitle">Add your spouse or other household members to build a combined family net worth.</p>
      </header>

      <div className="card" style={{ maxWidth: 480, marginBottom: 24 }}>
        <h3>Add a family member</h3>
        {error && <div className="error-banner">{error}</div>}
        <form onSubmit={addMember} className="inline-form">
          <input placeholder="e.g. Priya" value={name} onChange={(e) => setName(e.target.value)} required />
          <select value={relationship} onChange={(e) => setRelationship(e.target.value)}>
            <option value="spouse">Spouse</option>
            <option value="child">Child</option>
            <option value="other">Other</option>
          </select>
          <button className="btn-primary" type="submit">Add</button>
        </form>
      </div>

      <div className="card-grid">
        {members.map((m) => (
          <div className="card member-card" key={m.id}>
            <div>
              <div className="member-name">{m.name}</div>
              <div className="member-relation">{m.relationship_type}</div>
            </div>
            {m.relationship_type !== 'self' && (
              <button className="btn-ghost danger" onClick={() => removeMember(m.id)}>Remove</button>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
