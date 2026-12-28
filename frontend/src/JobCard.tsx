import type { Job } from './types'

function scoreClass(score: number) {
  if (score >= 75) return 'good'
  if (score >= 50) return 'ok'
  return 'low'
}

interface Props {
  job: Job
  scoring: boolean
  onScore: (id: number) => void
  onDelete: (id: number) => void
}

export function JobCard({ job, scoring, onScore, onDelete }: Props) {
  return (
    <article className="card job">
      <header>
        <div>
          <h3>{job.url ? <a href={job.url} target="_blank" rel="noreferrer">{job.title}</a> : job.title}</h3>
          <p className="muted">{job.company}{job.location && ` · ${job.location}`}</p>
        </div>
        {job.score && <span className={`badge ${scoreClass(job.score.score)}`}>{job.score.score}</span>}
      </header>

      {job.score ? (
        <div className="result">
          <p>{job.score.reason}</p>
          <SkillList label="Matched" items={job.score.matched_skills} kind="matched" />
          <SkillList label="Missing" items={job.score.missing_skills} kind="missing" />
        </div>
      ) : (
        <p className="muted">Not scored yet.</p>
      )}

      <footer>
        <button onClick={() => onScore(job.id)} disabled={scoring}>
          {scoring ? 'Scoring…' : job.score ? 'Score again' : 'Score with AI'}
        </button>
        <button className="secondary" onClick={() => onDelete(job.id)}>Delete</button>
      </footer>
    </article>
  )
}

function SkillList({ label, items, kind }: { label: string; items: string[]; kind: string }) {
  if (items.length === 0) return null
  return (
    <p className="skills">
      <strong>{label}:</strong> {items.map((s) => <span key={s} className={`chip ${kind}`}>{s}</span>)}
    </p>
  )
}
