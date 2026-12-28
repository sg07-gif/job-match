"""AI scoring with Pydantic AI.

The agent must return a validated JobScore. If the model's answer does not fit the
schema, Pydantic AI asks the model again (retries). If the primary model fails at the
API level (for example it was retired), FallbackModel switches to the second model.
"""
import os
from pathlib import Path

from pydantic_ai import Agent
from pydantic_ai.models.fallback import FallbackModel

from .config import settings
from .models import Job, JobScore

INSTRUCTIONS = (
    "You are a careful technical recruiter. Compare the job posting with the candidate profile. "
    "Score the match from 0 to 100, based only on what is written in both texts. "
    "Do not assume skills the profile does not mention. "
    "List matched and missing skills as short keywords. Keep the reason to two or three sentences."
)


def build_agent(model=None) -> Agent[None, JobScore]:
    if model is None:
        if settings.model == "demo":
            # Demo mode: no API key needed, returns a fixed example result.
            from pydantic_ai.models.test import TestModel
            model = TestModel(custom_output_args={
                "score": 72, "reason": "Demo mode: this is a sample result, not a real AI score.",
                "matched_skills": ["Java", "Spring Boot"], "missing_skills": ["Kafka"]})
        else:
            model = FallbackModel(settings.model, settings.fallback_model)
    return Agent(model, output_type=JobScore, instructions=INSTRUCTIONS, retries=2, defer_model_check=True)


def load_profile(path: str | None = None) -> str:
    # On hosting platforms without files, the profile text can come from an environment variable.
    text = os.getenv("JOBMATCH_PROFILE")
    if text and path is None:
        return text
    p = Path(path or settings.profile_path)
    if not p.exists():
        raise FileNotFoundError(f"Profile file not found: {p}. Set JOBMATCH_PROFILE_PATH.")
    return p.read_text(encoding="utf-8")


def build_prompt(job: Job, profile: str) -> str:
    return (
        f"CANDIDATE PROFILE:\n{profile}\n\n"
        f"JOB POSTING:\nTitle: {job.title}\nCompany: {job.company}\nLocation: {job.location}\n\n{job.description}"
    )


async def score_job(agent: Agent[None, JobScore], job: Job, profile: str) -> JobScore:
    result = await agent.run(build_prompt(job, profile))
    return result.output
