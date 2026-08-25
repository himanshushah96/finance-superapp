import { useEffect, useRef, useState } from 'react'
import api from '../api/client'

const MANUAL_TYPES = [
  { value: 'cash', label: 'Cash' },
  { value: 'real_estate', label: 'Real Estate' },
  { value: 'other', label: 'Other' },
]

export default function AddHoldingModal({ members, onClose, onAdded }) {
  const [mode, setMode] = useState('search') // 'search' | 'manual'
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])
  const [searching, setSearching] = useState(false)
  const [selectedAsset, setSelectedAsset] = useState(null)

  const [manualType, setManualType] = useState('cash')
  const [manualName, setManualName] = useState('')
  const [manualSymbol, setManualSymbol] = useState('')

  const [familyMemberId, setFamilyMemberId] = useState(members[0]?.id || '')
  const [quantity, setQuantity] = useState('')
  const [avgCost, setAvgCost] = useState('')
  const [accountName, setAccountName] = useState('')
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const debounceRef = useRef(null)

  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current)
    if (!query || query.length < 1 || mode !== 'search') {
      setResults([])
      return
    }
    debounceRef.current = setTimeout(async () => {
      setSearching(true)
      try {
        const { data } = await api.get('/assets/search', { params: { q: query } })
        setResults(data)
      } catch {
        setResults([])
      } finally {
        setSearching(false)
      }
    }, 350)
    return () => clearTimeout(debounceRef.current)
  }, [query, mode])

  const submit = async (e) => {
    e.preventDefault()
    setError('')

    let assetPayload
    if (mode === 'search') {
      if (!selectedAsset) {
        setError('Please search for and select a stock, ETF, or crypto symbol.')
        return
      }
      assetPayload = {
        symbol: selectedAsset.symbol,
        name: selectedAsset.name,
        asset_type: selectedAsset.asset_type,
        currency: selectedAsset.currency,
        exchange: selectedAsset.exchange,
      }
    } else {
      if (!manualName) {
        setError('Please give this asset a name.')
        return
      }
      assetPayload = {
        symbol: manualSymbol || manualName.toUpperCase().slice(0, 20),
        name: manualName,
        asset_type: manualType,
        currency: 'USD',
      }
    }

    setSaving(true)
    try {
      await api.post('/holdings', {
        family_member_id: familyMemberId,
        asset: assetPayload,
        quantity: parseFloat(quantity),
        avg_cost: avgCost ? parseFloat(avgCost) : null,
        account_name: accountName || null,
      })
      onAdded()
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not add holding')
    } finally {
      setSaving(false)
    }
  }

  const isManual = mode === 'manual'
  const quantityLabel = isManual && (manualType === 'cash' || manualType === 'real_estate')
    ? 'Current value ($)'
    : 'Quantity / shares'

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Add holding</h2>
          <button className="btn-icon" onClick={onClose}>✕</button>
        </div>

        <div className="tab-switch">
          <button className={mode === 'search' ? 'tab active' : 'tab'} onClick={() => setMode('search')} type="button">
            Search stock / ETF / crypto
          </button>
          <button className={mode === 'manual' ? 'tab active' : 'tab'} onClick={() => setMode('manual')} type="button">
            Cash / Real Estate / Other
          </button>
        </div>

        <form onSubmit={submit}>
          {error && <div className="error-banner">{error}</div>}

          {mode === 'search' ? (
            <div className="form-group">
              <label>Search symbol or company name</label>
              <input
                placeholder="e.g. AAPL, Apple, BTC-USD"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value)
                  setSelectedAsset(null)
                }}
              />
              {searching && <div className="hint">Searching…</div>}
              {!selectedAsset && results.length > 0 && (
                <div className="search-results">
                  {results.map((r) => (
                    <div key={`${r.symbol}-${r.exchange}`} className="search-result-row" onClick={() => { setSelectedAsset(r); setQuery(`${r.symbol} — ${r.name}`); setResults([]) }}>
                      <strong>{r.symbol}</strong> <span>{r.name}</span>
                      <span className="tag">{r.asset_type}</span>
                    </div>
                  ))}
                </div>
              )}
              {selectedAsset && (
                <div className="hint">Selected: {selectedAsset.symbol} · {selectedAsset.name}</div>
              )}
            </div>
          ) : (
            <>
              <div className="form-group">
                <label>Type</label>
                <select value={manualType} onChange={(e) => setManualType(e.target.value)}>
                  {MANUAL_TYPES.map((t) => (
                    <option key={t.value} value={t.value}>{t.label}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Name</label>
                <input placeholder="e.g. Primary Residence, Emergency Fund" value={manualName} onChange={(e) => setManualName(e.target.value)} />
              </div>
              <div className="form-group">
                <label>Symbol / identifier (optional)</label>
                <input placeholder="e.g. HOME-1" value={manualSymbol} onChange={(e) => setManualSymbol(e.target.value)} />
              </div>
            </>
          )}

          <div className="form-row">
            <div className="form-group">
              <label>Owner</label>
              <select value={familyMemberId} onChange={(e) => setFamilyMemberId(e.target.value)} required>
                {members.map((m) => (
                  <option key={m.id} value={m.id}>{m.name}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label>{quantityLabel}</label>
              <input type="number" step="any" value={quantity} onChange={(e) => setQuantity(e.target.value)} required />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Avg. cost / share (optional)</label>
              <input type="number" step="any" value={avgCost} onChange={(e) => setAvgCost(e.target.value)} disabled={isManual} />
            </div>
            <div className="form-group">
              <label>Account (optional)</label>
              <input placeholder="e.g. Fidelity 401k" value={accountName} onChange={(e) => setAccountName(e.target.value)} />
            </div>
          </div>

          <div className="modal-actions">
            <button type="button" className="btn-ghost" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={saving}>
              {saving ? 'Adding…' : 'Add holding'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
