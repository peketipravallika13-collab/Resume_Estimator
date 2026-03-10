export default function AlgorithmExplainer() {
  const steps = [
    {
      title: 'Step 1: File Parsing',
      desc: (
        <>
          Your uploaded resume (PDF, DOCX, or TXT) is read server-side using{' '}
          <span className="code-inline">pdfplumber</span> or{' '}
          <span className="code-inline">python-docx</span>. This extracts clean
          plain text, stripping headers and formatting noise.
        </>
      ),
    },
    {
      title: 'Step 2: Skill Extraction (NLP)',
      desc: (
        <>
          Both the resume text and the pasted job description are scanned against a
          curated dictionary of <strong>100+ tech skills</strong> using regex
          word-boundary matching (<span className="code-inline">re.search</span>).
          Each skill has multiple aliases (e.g., "nodejs", "node.js", "node js" all map to
          "Node.js"). This catches real-world spelling variation without requiring a
          heavy ML model.
        </>
      ),
    },
    {
      title: 'Step 3: Jaccard-Based Match Scoring',
      desc: (
        <>
          The score is calculated as:{' '}
          <span className="code-inline">
            Score = |Resume ∩ JD Skills| / |JD Skills| × 100
          </span>
          . This is a precision-lean metric — it answers: "What percentage of what
          the employer wants is actually on your resume?"
        </>
      ),
    },
    {
      title: 'Step 4: Gap Identification',
      desc: (
        <>
          The <em>missing skills</em> set is computed as{' '}
          <span className="code-inline">JD Skills − Resume Skills</span> (set difference).
          These are the exact skills the employer listed that your resume lacks.
        </>
      ),
    },
    {
      title: 'Step 5: Course Recommendations',
      desc: (
        <>
          Each missing skill is looked up in a hand-curated recommendation map that
          links it to the best free/affordable learning resource from platforms like
          Coursera, fast.ai, Kaggle Learn, and official documentation. Missing skills
          without a specific mapping fall back to a Coursera search link.
        </>
      ),
    },
    {
      title: 'Step 6: Persist to SQLite',
      desc: (
        <>
          After every analysis, the results are saved locally to a{' '}
          <span className="code-inline">skill_gap.db</span> SQLite file via
          SQLAlchemy ORM. This allows you to review your history, track improvement
          over time, and compare analyses — all <strong>completely private</strong> on
          your machine.
        </>
      ),
    },
  ]

  return (
    <div className="card">
      <div className="card-title">
        <div className="icon">⚙️</div>
        How the Algorithm Works
      </div>
      <div className="algo-steps">
        {steps.map((step, i) => (
          <div key={i} className="algo-step">
            <div className="step-num">{i + 1}</div>
            <div className="step-content">
              <h4>{step.title}</h4>
              <p>{step.desc}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
