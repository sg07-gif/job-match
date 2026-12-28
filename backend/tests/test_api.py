"""API tests. The real LLM is replaced by Pydantic AI's TestModel, so tests run offline and free."""
import pytest
from fastapi.testclient import TestClient
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.messages import ModelResponse, ToolCallPart
from pydantic_ai.models.test import TestModel

from app.db import JobRepository
from app.main import app, get_agent, get_profile, get_repo
from app.scoring import build_agent

JOB = {
    "title": "Java Backend Developer",
    "company": "Example GmbH",
    "location": "Koblenz",
    "url": "https://example.com/jobs/1",
    "description": "We build Spring Boot microservices on AWS with Docker and Kafka.",
}


@pytest.fixture
def client(tmp_path):
    repo = JobRepository(str(tmp_path / "test.db"))
    app.dependency_overrides[get_repo] = lambda: repo
    app.dependency_overrides[get_profile] = lambda: "Java, Spring Boot, AWS, Docker"
    app.dependency_overrides[get_agent] = lambda: build_agent(
        TestModel(custom_output_args={"score": 87, "reason": "Strong Java and AWS match.",
                                      "matched_skills": ["Java", "AWS"], "missing_skills": ["Kafka"]}))
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_add_and_list_jobs(client):
    created = client.post("/api/jobs", json=JOB)
    assert created.status_code == 201
    assert created.json()["score"] is None
    jobs = client.get("/api/jobs").json()
    assert len(jobs) == 1 and jobs[0]["company"] == "Example GmbH"


def test_validation_rejects_short_description(client):
    bad = {**JOB, "description": "too short"}
    assert client.post("/api/jobs", json=bad).status_code == 422


def test_score_job_returns_structured_result(client):
    job_id = client.post("/api/jobs", json=JOB).json()["id"]
    scored = client.post(f"/api/jobs/{job_id}/score")
    assert scored.status_code == 200
    body = scored.json()["score"]
    assert body["score"] == 87
    assert body["missing_skills"] == ["Kafka"]


def test_min_score_filter(client):
    job_id = client.post("/api/jobs", json=JOB).json()["id"]
    client.post(f"/api/jobs/{job_id}/score")
    assert len(client.get("/api/jobs?min_score=80").json()) == 1
    assert len(client.get("/api/jobs?min_score=90").json()) == 0


def test_score_unknown_job_returns_404(client):
    assert client.post("/api/jobs/999/score").status_code == 404


def test_invalid_ai_output_is_retried(client):
    """First answer breaks the schema (score 150), second is valid: Pydantic AI retries automatically."""
    calls = {"n": 0}

    def flaky(messages, info: AgentInfo) -> ModelResponse:
        calls["n"] += 1
        args = {"score": 150 if calls["n"] == 1 else 70, "reason": "ok", "matched_skills": [], "missing_skills": []}
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, args)])

    app.dependency_overrides[get_agent] = lambda: build_agent(FunctionModel(flaky))
    job_id = client.post("/api/jobs", json=JOB).json()["id"]
    res = client.post(f"/api/jobs/{job_id}/score")
    assert res.status_code == 200 and res.json()["score"]["score"] == 70
    assert calls["n"] == 2


def test_delete_job(client):
    job_id = client.post("/api/jobs", json=JOB).json()["id"]
    assert client.delete(f"/api/jobs/{job_id}").status_code == 204
    assert client.get(f"/api/jobs/{job_id}").status_code == 404


def test_profile_from_environment(monkeypatch):
    from app.scoring import load_profile
    monkeypatch.setenv("JOBMATCH_PROFILE", "Java, Spring Boot")
    assert load_profile() == "Java, Spring Boot"
