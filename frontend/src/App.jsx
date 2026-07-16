import { useState } from 'react'

const initialJob = 'React, TypeScript, Redux, AWS, Docker, CI/CD, REST APIs'

function App() {
  const [resumeFile, setResumeFile] = useState(null)
  const [jobDescription, setJobDescription] = useState(initialJob)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (!resumeFile) {
      setError('Please upload a resume file first.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    const formData = new FormData()
    formData.append('resume', resumeFile)
    formData.append('job_description', jobDescription)

    try {
      const apiBase = import.meta.env.VITE_API_BASE_URL?.replace(/\/+$/, '') || 'https://assigment1-kb5t.onrender.com'
      const response = await fetch(`${apiBase}/api/analyze`, {
        method: 'POST',
        body: formData
      })

      const data = await response.json()
      if (!response.ok) {
        throw new Error(data.error || 'Analysis failed')
      }

      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <div className="hero">
        <div>
          <h1>Skill Gap Checker</h1>
          <p>Upload a resume and compare it with a job description to uncover your strongest matches and the gaps you still need to close.</p>
        </div>
        <div className="badge">AI-assisted skill matching</div>
      </div>

      <div className="card">
        <form onSubmit={handleSubmit} className="grid form-grid">
          <div className="field">
            <label htmlFor="resume">Resume upload</label>
            <input id="resume" type="file" accept=".txt,.pdf,.docx" onChange={(event) => setResumeFile(event.target.files?.[0] || null)} />
          </div>
          <div className="field">
            <label htmlFor="job">Job description</label>
            <textarea id="job" value={jobDescription} onChange={(event) => setJobDescription(event.target.value)} />
          </div>
          <button type="submit" disabled={loading}>{loading ? 'Analyzing...' : 'Analyze Skills'}</button>
        </form>

        {error ? <p className="error">{error}</p> : null}

        {result ? (
          <div className="results">
            <div className="stat">
              <strong>Matched Skills</strong>
              <div>{result.matched_skills.length ? result.matched_skills.map((skill) => <span key={skill} className="chip">{skill}</span>) : <span>No matches found</span>}</div>
            </div>
            <div className="stat">
              <strong>Missing Skills</strong>
              <div>{result.missing_skills.length ? result.missing_skills.map((skill) => <span key={skill} className="chip">{skill}</span>) : <span>All requested skills are covered</span>}</div>
            </div>
            <div className="stat">
              <strong>Match Percentage</strong>
              <div>{result.match_percentage}%</div>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  )
}

export default App
