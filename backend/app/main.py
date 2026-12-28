"""FastAPI application: add job postings, list them and score them with an LLM."""
from functools import lru_cache

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import JobRepository
from .models import Job, JobCreate
from .scoring import build_agent, load_profile, score_job

app = FastAPI(title="Job Match API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache
def get_repo() -> JobRepository:
    return JobRepository(settings.db_path)


@lru_cache
def get_agent():
    return build_agent()


def get_profile() -> str:
    return load_profile()


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/jobs", response_model=list[Job])
def list_jobs(min_score: int | None = Query(default=None, ge=0, le=100), repo: JobRepository = Depends(get_repo)):
    return repo.list(min_score)


@app.post("/api/jobs", response_model=Job, status_code=status.HTTP_201_CREATED)
def add_job(data: JobCreate, repo: JobRepository = Depends(get_repo)):
    return repo.add(data)


@app.get("/api/jobs/{job_id}", response_model=Job)
def get_job(job_id: int, repo: JobRepository = Depends(get_repo)):
    job = repo.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.delete("/api/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(job_id: int, repo: JobRepository = Depends(get_repo)):
    if not repo.delete(job_id):
        raise HTTPException(status_code=404, detail="Job not found")


@app.post("/api/jobs/{job_id}/score", response_model=Job)
async def score(job_id: int, repo: JobRepository = Depends(get_repo),
                agent=Depends(get_agent), profile: str = Depends(get_profile)):
    job = repo.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    try:
        result = await score_job(agent, job, profile)
    except Exception as exc:  # model or network failure after retries and fallback
        raise HTTPException(status_code=502, detail=f"AI scoring failed: {type(exc).__name__}") from exc
    return repo.save_score(job_id, result)
