import { useState } from 'react'
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  ResponsiveContainer, Tooltip, Cell, PieChart, Pie, Legend
} from 'recharts'

// ── Platform Brand Colors ─────────────────────────────────────────────────────
const PLATFORM_META = {
  'Coursera':         { color: '#0056D2', emoji: '🎓' },
  'Google':           { color: '#4285F4', emoji: '🔵' },
  'Kaggle':           { color: '#20BEFF', emoji: '🏆' },
  'fast.ai':          { color: '#9b4dca', emoji: '⚡' },
  'Hugging Face':     { color: '#FF9D00', emoji: '🤗' },
  'AWS':              { color: '#FF9900', emoji: '☁️' },
  'AWS Certification':{ color: '#FF9900', emoji: '🏅' },
  'Microsoft Learn':  { color: '#0078D4', emoji: '🪟' },
  'Google Cloud':     { color: '#4285F4', emoji: '☁️' },
  'Azure':            { color: '#0078D4', emoji: '🔷' },
  'freeCodeCamp':     { color: '#0a0a23', emoji: '🔥' },
  'YouTube':          { color: '#FF0000', emoji: '▶️' },
  'Udemy':            { color: '#a435f0', emoji: '📚' },
  'edX':              { color: '#02262B', emoji: '🎒' },
  'DataCamp':         { color: '#03EF62', emoji: '📊' },
  'Stanford':         { color: '#8C1515', emoji: '🎓' },
  'Scrimba':          { color: '#00FDCA', emoji: '💻' },
  'Docker':           { color: '#2496ED', emoji: '🐳' },
  'Kubernetes.io':    { color: '#326CE5', emoji: '☸️' },
  'Linux Foundation': { color: '#333333', emoji: '🐧' },
  'KodeKloud':        { color: '#326CE5', emoji: '🎯' },
  'GitHub Skills':    { color: '#24292F', emoji: '🐙' },
  'Atlassian':        { color: '#0052CC', emoji: '📋' },
  'Scrum.org':        { color: '#009FDA', emoji: '🔄' },
  'PMI':              { color: '#00A9CE', emoji: '📊' },
  'Python.org':       { color: '#3776AB', emoji: '🐍' },
  'MDN Web Docs':     { color: '#000000', emoji: '📖' },
  'The Odin Project': { color: '#D22B2B', emoji: '🗡️' },
  'TryHackMe':        { color: '#1DB954', emoji: '🛡️' },
  'CompTIA':          { color: '#C8202A', emily: '🔒' },
  'PlayWithDocker':   { color: '#2496ED', emoji: '🐳' },
  'SQLZoo':           { color: '#00758F', emoji: '🗄️' },
  'Mode Analytics':   { color: '#E8453C', emoji: '📊' },
  'DataTalks.Club':   { color: '#2C3E50', emoji: '🎤' },
  'Databricks':       { color: '#FF3621', emoji: '⚡' },
  'Tableau':          { color: '#E97627', emoji: '📈' },
  'DeepLearning.AI':  { color: '#00B9F1', emoji: '🧠' },
  'Weights & Biases': { color: '#FFBE00', emoji: '📊' },
  'MLflow':           { color: '#0194E2', emoji: '🔄' },
  'CryptoZombies':    { color: '#00A878', emoji: '🧟' },
  'OverTheWire':      { color: '#1C1C1C', emoji: '🏴' },
  'Flutter.dev':      { color: '#54C5F8', emoji: '💙' },
  'Prompt Engineering Guide': { color: '#6c5ce7', emoji: '🔮' },
}

function getPlatformMeta(platform) {
  return PLATFORM_META[platform] || { color: '#6c5ce7', emoji: '📖' }
}

// ── Animated Score Ring ───────────────────────────────────────────────────────
function ScoreRing({ score, matchedCount = 0, jdCount = 0 }) {
  const radius = 72
  const stroke = 10
  const normalizedRadius = radius - stroke / 2
  const circumference = normalizedRadius * 2 * Math.PI
  const strokeDashoffset = circumference - (Math.min(score, 100) / 100) * circumference
  const noJdSkills = jdCount === 0
  const color = noJdSkills ? '#fdcb6e' : score >= 70 ? '#00b894' : score >= 40 ? '#fdcb6e' : '#e17055'
  const verdict = noJdSkills
    ? { label: 'No JD Skills Detected 📋', tip: 'Paste a detailed job description listing required tech skills.' }
    : score >= 70 ? { label: 'Strong Match 🎯', tip: "You're well qualified!" }
    : score >= 40 ? { label: 'Moderate Match 🔶', tip: 'A few key skills will boost your profile.' }
    : { label: 'Weak Match ⚠️', tip: 'Focus on the missing skills below to get interview-ready.' }

  return (
    <div className="score-section">
      <div className="score-ring-container">
        <svg height={radius * 2} width={radius * 2} style={{ filter: `drop-shadow(0 0 12px ${color}55)` }}>
          <circle stroke="rgba(255,255,255,0.05)" fill="transparent" strokeWidth={stroke} r={normalizedRadius} cx={radius} cy={radius} />
          <circle
            stroke={color} fill="transparent" strokeWidth={stroke}
            strokeDasharray={`${circumference} ${circumference}`}
            style={{ strokeDashoffset, transition: 'stroke-dashoffset 1.4s cubic-bezier(0.4,0,0.2,1)', transform: 'rotate(-90deg)', transformOrigin: '50% 50%' }}
            strokeLinecap="round" r={normalizedRadius} cx={radius} cy={radius}
          />
        </svg>
        <div className="score-text">
          <span className="score-number" style={{ color }}>{score}%</span>
          <span className="score-label">Match</span>
        </div>
      </div>
      <div className="score-meta">
        <h3 style={{ color }}>{verdict.label}</h3>
        <p>{verdict.tip}</p>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginTop: '6px' }}>
          {noJdSkills ? (
            <>Could not extract recognizable skills from the job description.</>
          ) : (
            <>
              <strong style={{ color: 'var(--text-primary)' }}>{matchedCount}</strong> of{' '}
              <strong style={{ color: 'var(--text-primary)' }}>{jdCount}</strong> JD skills matched ({score}%).
            </>
          )}
        </p>
      </div>
    </div>
  )
}

// ── Skill Chips ───────────────────────────────────────────────────────────────
function SkillChips({ skills, chipClass, emptyMsg = 'None detected.' }) {
  if (!skills || skills.length === 0)
    return <p className="no-skills">{emptyMsg}</p>
  return (
    <div className="skills-list">
      {skills.map(s => (
        <span key={s} className={`skill-chip ${chipClass}`}>{s}</span>
      ))}
    </div>
  )
}

// ── Horizontal bar chart ───────────────────────────────────────────────────────
function SkillBars({ skills, color }) {
  if (!skills || skills.length === 0)
    return <p className="no-skills">No skills in this category.</p>
  return (
    <div className="chart-container">
      {skills.slice(0, 12).map((skill, i) => (
        <div key={skill} className="chart-bar-row">
          <div className="chart-bar-label" title={skill}>{skill}</div>
          <div className="chart-bar-track">
            <div className={`chart-bar-fill ${color === 'red' ? 'red' : ''}`}
              style={{ width: `${Math.max(25, 100 - i * 6)}%` }} />
          </div>
          <div className="chart-bar-value">{color === 'red' ? '!' : '✓'}</div>
        </div>
      ))}
      {skills.length > 12 && (
        <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginTop: '8px' }}>
          +{skills.length - 12} more…
        </p>
      )}
    </div>
  )
}

// ── Donut overview chart ───────────────────────────────────────────────────────
function DonutChart({ matched, missing, resumeOnly }) {
  const data = [
    { name: 'Matched', value: matched, fill: '#00b894' },
    { name: 'Missing', value: missing, fill: '#e17055' },
    { name: 'Bonus Skills', value: resumeOnly, fill: '#6c5ce7' },
  ].filter(d => d.value > 0)

  if (data.length === 0) return <p className="no-skills">No data to chart.</p>

  return (
    <ResponsiveContainer width="100%" height={220} minWidth={0}>
      <PieChart>
        <Pie data={data} cx="50%" cy="50%" innerRadius={55} outerRadius={85}
          paddingAngle={3} dataKey="value">
          {data.map((entry, index) => (
            <Cell key={index} fill={entry.fill} />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{ background: '#16161f', border: '1px solid rgba(255,255,255,0.07)', borderRadius: '10px' }}
          labelStyle={{ color: '#f0f0f8', fontWeight: 700 }}
          itemStyle={{ color: '#a0a0b8' }}
        />
        <Legend iconType="circle" iconSize={8}
          formatter={(value) => <span style={{ color: 'var(--text-secondary)', fontSize: '0.82rem' }}>{value}</span>}
        />
      </PieChart>
    </ResponsiveContainer>
  )
}

// ── Platform Badge ─────────────────────────────────────────────────────────────
function PlatformBadge({ name }) {
  const meta = getPlatformMeta(name)
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center', gap: '5px',
      background: `${meta.color}22`, border: `1px solid ${meta.color}44`,
      color: meta.color, padding: '3px 10px', borderRadius: '100px',
      fontSize: '0.72rem', fontWeight: 700,
    }}>
      {meta.emoji} {name}
    </span>
  )
}

// ── Single Resource Row ────────────────────────────────────────────────────────
function ResourceRow({ r }) {
  return (
    <a href={r.url} target="_blank" rel="noopener noreferrer" className="resource-row">
      <div className="resource-row-left">
        <PlatformBadge name={r.platform} />
        <span className="resource-title">{r.title}</span>
      </div>
      <div className="resource-row-right">
        <span className={`resource-pill ${r.free ? 'pill-free' : 'pill-paid'}`}>
          {r.free ? '✅ Free' : '💳 Paid'}
        </span>
        <span className="resource-pill pill-level">{r.level}</span>
        <span className="resource-pill pill-duration">⏱ {r.duration}</span>
        {r.has_cert && (
          <a href={r.cert_url || r.url} target="_blank" rel="noopener noreferrer"
            className="resource-pill pill-cert"
            onClick={e => e.stopPropagation()}>
            🏅 Certificate
          </a>
        )}
        <span className="resource-arrow">→</span>
      </div>
    </a>
  )
}

// ── Full Recommendation Card (missing skill) ──────────────────────────────────
function RecommendationCard({ rec }) {
  const [expanded, setExpanded] = useState(false)
  const visible = expanded ? rec.resources : rec.resources.slice(0, 2)

  return (
    <div className="rec-block">
      <div className="rec-block-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span className="skill-chip skill-chip-red">{rec.skill}</span>
          {rec.priority === 'high' && (
            <span className="rec-priority-badge">⭐ High Priority</span>
          )}
        </div>
        <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
          {rec.resources.length} resource{rec.resources.length > 1 ? 's' : ''}
        </span>
      </div>

      <div className="rec-resources">
        {visible.map((r, i) => <ResourceRow key={i} r={r} />)}
      </div>

      {rec.resources.length > 2 && (
        <button className="rec-expand-btn" onClick={() => setExpanded(!expanded)}>
          {expanded ? '▲ Show less' : `▼ Show ${rec.resources.length - 2} more options`}
        </button>
      )}
    </div>
  )
}

// ── Additional Suggestions Card ────────────────────────────────────────────────
function SuggestionCard({ s }) {
  return (
    <div className="suggestion-card">
      <div className="suggestion-header">
        <span className="skill-chip skill-chip-purple">{s.skill}</span>
        <span className="suggestion-reason">
          💡 Because you know: {s.because_of.join(', ')}
        </span>
      </div>
      <div style={{ marginTop: '10px' }}>
        {s.resources.map((r, i) => <ResourceRow key={i} r={r} />)}
      </div>
    </div>
  )
}

// ── Main export ──────────────────────────────────────────────────────────────
export default function ResultsDashboard({ result }) {
  const {
    match_score = 0,
    matched_skills = [], missing_skills = [],
    resume_skills = [], jd_skills = [],
    recommendations = [], additional_suggestions = [],
    job_title,
  } = result

  const bonusSkills = resume_skills.filter(s => !matched_skills.includes(s))
  const resumeOnly = bonusSkills.length

  return (
    <div className="fade-up">

      {/* ── Score + Donut ─────────────────────────────────────────────────── */}
      <div className="results-grid" style={{ marginBottom: '24px' }}>
        <div className="card">
          <div className="card-title">
            <div className="icon">📊</div>
            Match Score
            {job_title && <span className="badge badge-blue" style={{ marginLeft: 'auto' }}>{job_title}</span>}
          </div>
          <ScoreRing score={match_score} matchedCount={matched_skills.length} jdCount={jd_skills.length} />
          <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', marginTop: '16px' }}>
            <span className="badge badge-green">✅ {matched_skills.length} Matched</span>
            <span className="badge badge-red">❌ {missing_skills.length} Missing</span>
            <span className="badge badge-blue">📄 {resume_skills.length} In Resume</span>
            <span className="badge badge-blue">📋 {jd_skills.length} Required</span>
          </div>
        </div>

        <div className="card">
          <div className="card-title"><div className="icon">🍩</div>Skill Breakdown</div>
          <DonutChart matched={matched_skills.length} missing={missing_skills.length} resumeOnly={resumeOnly} />
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textAlign: 'center', marginTop: '4px' }}>
            Bonus Skills = skills in your resume not required by this JD
          </p>
        </div>
      </div>

      {/* ── Matched & Missing Chips ─────────────────────────────────────────── */}
      <div className="results-grid" style={{ marginBottom: '24px' }}>
        <div className="card">
          <div className="card-title"><div className="icon">✅</div>Matched Skills ({matched_skills.length})</div>
          <SkillChips skills={matched_skills} chipClass="skill-chip-green" emptyMsg="No common skills found between resume and JD." />
        </div>
        <div className="card">
          <div className="card-title"><div className="icon">❌</div>Missing Skills ({missing_skills.length})</div>
          <SkillChips
            skills={missing_skills}
            chipClass="skill-chip-red"
            emptyMsg={jd_skills.length === 0
              ? 'No skills detected in the job description.'
              : '🎉 Your resume covers everything in this job description!'}
          />
        </div>
      </div>

      {/* ── Skill Bars ─────────────────────────────────────────────────────── */}
      <div className="results-grid" style={{ marginBottom: '24px' }}>
        <div className="card">
          <div className="card-title"><div className="icon">📈</div>Matched Skills — Strength</div>
          <SkillBars skills={matched_skills} color="green" />
        </div>
        <div className="card">
          <div className="card-title"><div className="icon">📉</div>Missing Skills — Priority</div>
          <SkillBars skills={missing_skills} color="red" />
        </div>
      </div>

      {/* ── Full Resume Skills & Bonus Skills ────────────────────────────── */}
      <div className="results-grid" style={{ marginBottom: '24px' }}>
        <div className="card">
          <div className="card-title"><div className="icon">📄</div>All Skills Detected in Your Resume ({resume_skills.length})</div>
          <SkillChips skills={resume_skills} chipClass="skill-chip-purple" emptyMsg="No recognisable tech skills found. Try uploading a more detailed resume." />
        </div>
        <div className="card">
          <div className="card-title"><div className="icon">✨</div>Bonus Skills in Resume ({bonusSkills.length})</div>
          <SkillChips skills={bonusSkills} chipClass="skill-chip-purple" emptyMsg="All detected resume skills directly matched this role." />
        </div>
      </div>

      {/* ── Gap Recommendations ─────────────────────────────────────────────── */}
      {missing_skills.length > 0 && (
        <div className="card" style={{ marginBottom: '24px' }}>
          <div className="card-title"><div className="icon">🎓</div>
            Learn These Skills &amp; Add to Your Resume
            <span className="badge badge-red" style={{ marginLeft: 'auto' }}>
              {missing_skills.length} Skills to Learn
            </span>
          </div>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '20px', lineHeight: 1.6 }}>
            {match_score === 0
              ? 'Your resume currently matched 0% of the required skills for this role. Start by learning these required skills and adding them to your resume:'
              : `You already cover ${match_score}% of the role requirements. Learn these remaining skills and add them to your resume to reach 100%:`}
          </p>
          {recommendations.map((rec, i) => (
            <RecommendationCard key={rec.skill || i} rec={rec} />
          ))}
        </div>
      )}

      {jd_skills.length === 0 && (
        <div className="card" style={{ marginBottom: '24px', textAlign: 'center', padding: '40px 24px' }}>
          <div style={{ fontSize: '48px', marginBottom: '12px' }}>📋</div>
          <h3 style={{ color: 'var(--accent-yellow, #fdcb6e)', marginBottom: '8px' }}>No Skills Detected in Job Description</h3>
          <p style={{ color: 'var(--text-secondary)' }}>
            Paste a full job description listing specific skills (e.g. Python, React, SQL, Docker, Machine Learning) so the analyzer can compute an accurate match score.
          </p>
        </div>
      )}

      {jd_skills.length > 0 && missing_skills.length === 0 && (
        <div className="card" style={{ marginBottom: '24px', textAlign: 'center', padding: '48px 24px' }}>
          <div style={{ fontSize: '56px', marginBottom: '16px' }}>🎉</div>
          <h3 style={{ color: 'var(--accent-green)', marginBottom: '8px' }}>Perfect Match!</h3>
          <p style={{ color: 'var(--text-secondary)' }}>
            Your resume already covers every skill mentioned in this job description.
          </p>
        </div>
      )}

      {/* ── Additional Suggestions ─────────────────────────────────────────── */}
      {additional_suggestions && additional_suggestions.length > 0 && (
        <div className="card">
          <div className="card-title">
            <div className="icon">💡</div>
            Bonus: Recommended Upskilling Based on Your Existing Skills
            <span className="badge badge-blue" style={{ marginLeft: 'auto' }}>
              {additional_suggestions.length} Suggestions
            </span>
          </div>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '20px', lineHeight: 1.6 }}>
            These skills aren't required by this JD, but learning them will make your profile significantly stronger and more marketable.
          </p>
          {additional_suggestions.map((s, i) => (
            <SuggestionCard key={s.skill || i} s={s} />
          ))}
        </div>
      )}
    </div>
  )
}
