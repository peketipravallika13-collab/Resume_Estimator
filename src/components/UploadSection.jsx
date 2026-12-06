import { useState, useRef } from 'react'

const MAX_FILE_SIZE = 5 * 1024 * 1024 // 5 MB

export default function UploadSection({ onAnalyze, loading }) {
  const [file, setFile] = useState(null)
  const [dragOver, setDragOver] = useState(false)
  const [jobTitle, setJobTitle] = useState('')
  const [jdText, setJdText] = useState('')
  const [error, setError] = useState('')
  const fileInputRef = useRef(null)

  const handleFile = (f) => {
    setError('')
    if (!f) return
    const allowed = ['pdf', 'docx', 'doc', 'txt']
    const ext = f.name.split('.').pop()?.toLowerCase()
    if (!allowed.includes(ext)) {
      setError(`Unsupported format ".${ext}". Please upload a PDF, DOCX, or TXT file.`)
      return
    }
    if (f.size > MAX_FILE_SIZE) {
      setError('File too large. Maximum size is 5 MB.')
      return
    }
    setFile(f)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    handleFile(e.dataTransfer.files[0])
  }

  const handleSubmit = () => {
    setError('')
    if (!file) { setError('Please upload your resume first.'); return }
    if (!jobTitle.trim() && !jdText.trim()) {
      setError('Please enter a target role or paste the job description.')
      return
    }
    onAnalyze({ file, jdText, jobTitle })
  }

  const formatSize = (bytes) =>
    bytes < 1024 * 1024
      ? `${(bytes / 1024).toFixed(1)} KB`
      : `${(bytes / (1024 * 1024)).toFixed(1)} MB`

  return (
    <div>
      <div className="form-grid">
        {/* ── Resume Upload ── */}
        <div>
          <label className="input-label">📄 Upload Resume</label>
          <div
            className={`upload-zone ${dragOver ? 'drag-over' : ''}`}
            onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleDrop}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.doc,.txt"
              onChange={(e) => handleFile(e.target.files[0])}
              id="resume-upload"
            />
            <div className="upload-icon">📤</div>
            <p>
              <strong>Drag & drop your resume here</strong>
              <br />or click to browse
              <br /><span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>PDF, DOCX, TXT • Max 5 MB</span>
            </p>
          </div>

          {file && (
            <div className="file-selected">
              <div className="file-icon">✅</div>
              <div>
                <div className="file-name">{file.name}</div>
                <div className="file-size">{formatSize(file.size)}</div>
              </div>
              <button
                onClick={() => { setFile(null); if (fileInputRef.current) fileInputRef.current.value = '' }}
                style={{ marginLeft: 'auto', background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer', fontSize: '1.2rem' }}
                title="Remove file"
              >✕</button>
            </div>
          )}
        </div>

        {/* ── JD Input ── */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          <div>
            <label className="input-label" htmlFor="job-title">💼 Target Role / Job Title *</label>
            <input
              id="job-title"
              className="styled-input"
              type="text"
              placeholder="e.g., Web Development, ML Engineer, Data Scientist"
              value={jobTitle}
              onChange={(e) => setJobTitle(e.target.value)}
            />
          </div>
          <div style={{ flex: 1 }}>
            <label className="input-label" htmlFor="jd-text">📋 Job Description (Optional if Role entered)</label>
            <textarea
              id="jd-text"
              className="styled-textarea"
              style={{ height: '175px' }}
              placeholder="Paste the full job description here (or leave brief if comparing against the Target Role above)..."
              value={jdText}
              onChange={(e) => setJdText(e.target.value)}
            />
          </div>
        </div>
      </div>

      {error && (
        <div className="error-alert">
          <span>⚠️</span>
          <span>{error}</span>
        </div>
      )}

      <button
        id="analyze-btn"
        className="btn-primary"
        onClick={handleSubmit}
        disabled={loading}
        style={{ marginTop: '16px' }}
      >
        {loading ? (
          <>
            <div className="spinner" />
            Analyzing your resume...
          </>
        ) : (
          <>
            <span>🔍</span>
            Analyze Skill Gaps
          </>
        )}
      </button>
    </div>
  )
}
