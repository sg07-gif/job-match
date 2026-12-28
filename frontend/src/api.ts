import type { Job, JobInput } from './types'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`/api${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(typeof body.detail === 'string' ? body.detail : `Request failed (${res.status})`)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}

export const api = {
  listJobs: (minScore?: number) => request<Job[]>(minScore ? `/jobs?min_score=${minScore}` : '/jobs'),
  addJob: (job: JobInput) =>
    request<Job>('/jobs', { method: 'POST', body: JSON.stringify({ ...job, url: job.url || null }) }),
  scoreJob: (id: number) => request<Job>(`/jobs/${id}/score`, { method: 'POST' }),
  deleteJob: (id: number) => request<void>(`/jobs/${id}`, { method: 'DELETE' }),
}
