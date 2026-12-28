export interface JobScore {
  score: number
  reason: string
  matched_skills: string[]
  missing_skills: string[]
}

export interface Job {
  id: number
  title: string
  company: string
  location: string
  url: string | null
  description: string
  created_at: string
  score: JobScore | null
  scored_at: string | null
}

export type JobInput = Pick<Job, 'title' | 'company' | 'location' | 'description'> & { url?: string }
