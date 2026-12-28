import { useCallback, useEffect, useState } from 'react'
import { api } from './api'
import { JobCard } from './JobCard'
import { JobForm } from './JobForm'
import type { Job, JobInput } from './types'

export default function App() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [minScore, setMinScore] = useState(0)
  const [scoringId, setScoringId] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)

  const load = useCallback(async () => {
    try {
      setJobs(await api.listJobs(minScore || undefined))
      setError(null)
    } catch (e) {
      setError((e as Error).message)
    }
  }, [minScore])

  useEffect(() => { load() }, [load])

  async function addJob(job: JobInput) {
    try {
      await api.addJob(job)
      await load()
    } catch (e) {
      setError((e as Error).message)
    }
  }

  async function scoreJob(id: number) {
    setScoringId(id)
    try {
      const updated = await api.scoreJob(id)
      setJobs((all) => all.map((j) => (j.id === id ? updated : j)))
      setError(null)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setScoringId(null)
    }
  }

  async function deleteJob(id: number) {
    await api.deleteJob(id)
    setJobs((all) => all.filter((j) => j.id !== id))
  }

  return (
    <main>
      <h1>Job Match</h1>
      <p className="muted">Paste a job posting and let an LLM score how well it fits your profile.</p>

      <JobForm onAdd={addJob} />

      <div className="toolbar">
        <label>
          Minimum score: <strong>{minScore}</strong>
          <input type="range" min={0} max={100} step={5} value={minScore} onChange={(e) => setMinScore(Number(e.target.value))} />
        </label>
      </div>

      {error && <p className="error" role="alert">{error}</p>}

      {jobs.length === 0 ? (
        <p className="muted">No jobs yet.</p>
      ) : (
        jobs.map((job) => (
          <JobCard key={job.id} job={job} scoring={scoringId === job.id} onScore={scoreJob} onDelete={deleteJob} />
        ))
      )}
    </main>
  )
}
