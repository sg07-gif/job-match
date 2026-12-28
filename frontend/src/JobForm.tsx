import { useState } from 'react'
import type { JobInput } from './types'

const empty: JobInput = { title: '', company: '', location: '', url: '', description: '' }

export function JobForm({ onAdd }: { onAdd: (job: JobInput) => Promise<void> }) {
  const [form, setForm] = useState<JobInput>(empty)
  const [busy, setBusy] = useState(false)
  const set = (key: keyof JobInput) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) =>
    setForm({ ...form, [key]: e.target.value })

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    setBusy(true)
    try {
      await onAdd(form)
      setForm(empty)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form className="card form" onSubmit={submit}>
      <h2>Add a job posting</h2>
      <div className="row">
        <input required placeholder="Job title" value={form.title} onChange={set('title')} />
        <input required placeholder="Company" value={form.company} onChange={set('company')} />
      </div>
      <div className="row">
        <input placeholder="Location" value={form.location} onChange={set('location')} />
        <input type="url" placeholder="Link (optional)" value={form.url} onChange={set('url')} />
      </div>
      <textarea required minLength={20} rows={5} placeholder="Paste the job description" value={form.description} onChange={set('description')} />
      <button type="submit" disabled={busy}>{busy ? 'Saving…' : 'Add job'}</button>
    </form>
  )
}
