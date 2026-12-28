"""API and AI output models. The AI must return exactly JobScore, validated by Pydantic."""
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl


class JobScore(BaseModel):
    score: int = Field(ge=0, le=100, description="How well the job matches the profile, 0 to 100")
    reason: str = Field(max_length=600, description="Two or three sentences explaining the score")
    matched_skills: list[str] = Field(default_factory=list, description="Skills from the job that the profile has")
    missing_skills: list[str] = Field(default_factory=list, description="Skills from the job that the profile lacks")


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    location: str = Field(default="", max_length=200)
    url: HttpUrl | None = None
    description: str = Field(min_length=20, max_length=20000)


class Job(JobCreate):
    id: int
    created_at: datetime
    score: JobScore | None = None
    scored_at: datetime | None = None
