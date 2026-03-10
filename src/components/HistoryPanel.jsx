import { useState, useEffect } from 'react'
import axios from 'axios'

const API = 'http://localhost:8000'

function scoreClass(score) {
  if (score >= 70) return 'score-high'
  if (score >= 40) return 'score-med'
  return 'score-low'
}

function formatDate(iso) {
  if (!iso) return '—'
  return new Date(iso).toLocaleString('en-IN', {
    day: '2-digit', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

export default function HistoryPanel({ onLoadResult }) {
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchHistory = async () => {
    setLoading(true)
    setError('')
    try {
      const { data } = await axios.get(`${API}/history`)
      setHistory(data)
    } catch {
      setError('Could not load history. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchHistory() }, [])

  const handleLoad = async (id) => {
    try {
      const { data } = await axios.get(`${API}/history/${id}`)
      onLoadResult(data)
    } catch {
      alert('Could not load this record.')
    }
  }

  const handleDelete = async (e, id) => {
    e.stopPropagation()
    if (!window.confirm('Delete this analysis?')) return
    try {
      await axios.delete(`${API}/history/${id}`)
      setHistory((prev) => prev.filter((h) => h.id !== id))
    } catch {
      alert('Could not delete record.')
    }
  }

  if (loading) return (
    <div style={{ padding: '20px 0' }}>
      {[1,2,3].map(i => (
        <div key={i} className="skeleton" style={{ height: '60px', marginBottom: '12px' }} />
      ))}
    </div>
  )

  if (error) return (
    <div className="error-alert">
      <span>⚠️</span>
      <span>{error}</span>
    </div>
  )

  if (history.length === 0) return (
    <div className="empty-state">
      <div className="empty-icon">🗂️</div>
      <p>No analyses yet. Run your first analysis above!</p>
    </div>
  )

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
          Click any row to reload that result.
        </p>
        <button
          onClick={fetchHistory}
          style={{
            background: 'none', border: '1px solid var(--border)',
            borderRadius: '8px', padding: '6px 14px',
            color: 'var(--text-secondary)', cursor: 'pointer', fontSize: '0.8rem',
          }}
        >
          🔄 Refresh
        </button>
      </div>

      {history.map((item) => (
        <div
          key={item.id}
          className="history-item"
          onClick={() => handleLoad(item.id)}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => e.key === 'Enter' && handleLoad(item.id)}
        >
          <div className={`history-score ${scoreClass(item.match_score)}`}>
            {item.match_score}%
          </div>
          <div className="history-info" style={{ flex: 1 }}>
            <h4>{item.resume_filename}</h4>
            <p>{item.job_title || 'No job title'} &nbsp;•&nbsp; {formatDate(item.created_at)}</p>
          </div>
          <button
            onClick={(e) => handleDelete(e, item.id)}
            title="Delete"
            style={{
              background: 'none', border: 'none', color: 'var(--text-muted)',
              cursor: 'pointer', fontSize: '1.1rem', padding: '4px 8px',
            }}
          >
            🗑
          </button>
        </div>
      ))}
    </div>
  )
}
