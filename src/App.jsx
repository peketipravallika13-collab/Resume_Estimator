import { useState } from 'react'
import axios from 'axios'
import './index.css'
import UploadSection from './components/UploadSection'
import ResultsDashboard from './components/ResultsDashboard'
import AlgorithmExplainer from './components/AlgorithmExplainer'
import HistoryPanel from './components/HistoryPanel'

const API = 'http://localhost:8000'

const TABS = ['Analyzer', 'History', 'How It Works']

export default function App() {
  const [activeTab, setActiveTab] = useState('Analyzer')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [apiError, setApiError] = useState('')

  const handleAnalyze = async ({ file, jdText, jobTitle }) => {
    setLoading(true)
    setResult(null)
    setApiError('')

    const formData = new FormData()
    formData.append('resume', file)
    formData.append('job_description', jdText)
    formData.append('job_title', jobTitle)

    try {
      const { data } = await axios.post(`${API}/analyze`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 60000,
      })
      setResult(data)
      // Auto-scroll to results
      setTimeout(() => {
        document.getElementById('results-section')?.scrollIntoView({ behavior: 'smooth' })
      }, 200)
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Unknown error. Is the backend running?'
      setApiError(typeof msg === 'string' ? msg : JSON.stringify(msg))
    } finally {
      setLoading(false)
    }
  }

  const handleLoadHistoryResult = (data) => {
    setResult(data)
    setActiveTab('Analyzer')
    setTimeout(() => {
      document.getElementById('results-section')?.scrollIntoView({ behavior: 'smooth' })
    }, 200)
  }

  return (
    <div className="app-wrapper">
      {/* ── Header ── */}
      <header className="app-header">
        <div className="header-badge">
          <span>🤖</span> AI-Powered Resume Tool
        </div>
        <h1 className="app-title">Resume Skill Gap Analyzer</h1>
        <p className="app-subtitle">
          Upload your resume, paste a job description, and instantly discover
          the skills you need to land your dream job — powered by NLP.
        </p>
      </header>

      {/* ── Tabs ── */}
      <div className="tabs">
        {TABS.map((tab) => (
          <button
            key={tab}
            className={`tab ${activeTab === tab ? 'active' : ''}`}
            onClick={() => setActiveTab(tab)}
            id={`tab-${tab.replace(/\s+/g, '-').toLowerCase()}`}
          >
            {tab === 'Analyzer' && '🔍 '}
            {tab === 'History' && '🗂 '}
            {tab === 'How It Works' && '⚙️ '}
            {tab}
          </button>
        ))}
      </div>

      {/* ── Tab: Analyzer ── */}
      {activeTab === 'Analyzer' && (
        <>
          <div className="card">
            <div className="card-title">
              <div className="icon">📂</div>
              Upload Resume & Job Description
            </div>
            <UploadSection onAnalyze={handleAnalyze} loading={loading} />

            {apiError && (
              <div className="error-alert" style={{ marginTop: '16px' }}>
                <span>🚨</span>
                <span>{apiError}</span>
              </div>
            )}
          </div>

          {result && (
            <div id="results-section" style={{ marginTop: '32px' }}>
              <div className="section-divider">
                <h2>📊 Analysis Results</h2>
              </div>
              <ResultsDashboard result={result} />
            </div>
          )}
        </>
      )}

      {/* ── Tab: History ── */}
      {activeTab === 'History' && (
        <div className="card">
          <div className="card-title">
            <div className="icon">🗂</div>
            Analysis History (SQLite)
          </div>
          <HistoryPanel onLoadResult={handleLoadHistoryResult} />
        </div>
      )}

      {/* ── Tab: How It Works ── */}
      {activeTab === 'How It Works' && <AlgorithmExplainer />}

      {/* ── Footer ── */}
      <footer style={{ textAlign: 'center', marginTop: '60px', color: 'var(--text-muted)', fontSize: '0.8rem' }}>
        <p>
          Built with ❤️ for Hackathon &nbsp;•&nbsp; React + FastAPI + SQLite + NLP
          &nbsp;•&nbsp; Your data stays local 🔐
        </p>
      </footer>
    </div>
  )
}
