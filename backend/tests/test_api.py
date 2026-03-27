import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import JobDescription
from app.models.resume import Resume


@pytest.mark.asyncio
class TestHealthEndpoint:
    async def test_health_check(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


@pytest.mark.asyncio
class TestJobEndpoints:
    async def test_create_job(self, client: AsyncClient, auth_headers, sample_job_data):
        response = await client.post("/api/jobs/", json=sample_job_data, headers=auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == sample_job_data["title"]
        assert data["required_skills"] == sample_job_data["required_skills"]

    async def test_list_jobs(self, client: AsyncClient, auth_headers, sample_job_data):
        await client.post("/api/jobs/", json=sample_job_data, headers=auth_headers)
        response = await client.get("/api/jobs/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1

    async def test_get_job(self, client: AsyncClient, auth_headers, sample_job_data):
        create_resp = await client.post("/api/jobs/", json=sample_job_data, headers=auth_headers)
        job_id = create_resp.json()["id"]
        response = await client.get(f"/api/jobs/{job_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["title"] == sample_job_data["title"]

    async def test_update_job(self, client: AsyncClient, auth_headers, sample_job_data):
        create_resp = await client.post("/api/jobs/", json=sample_job_data, headers=auth_headers)
        job_id = create_resp.json()["id"]
        response = await client.put(
            f"/api/jobs/{job_id}",
            json={"title": "Updated Title"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.json()["title"] == "Updated Title"

    async def test_delete_job(self, client: AsyncClient, auth_headers, sample_job_data):
        create_resp = await client.post("/api/jobs/", json=sample_job_data, headers=auth_headers)
        job_id = create_resp.json()["id"]
        response = await client.delete(f"/api/jobs/{job_id}", headers=auth_headers)
        assert response.status_code == 204

    async def test_get_job_not_found(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/jobs/99999", headers=auth_headers)
        assert response.status_code == 404

    async def test_create_job_no_auth(self, client: AsyncClient, sample_job_data):
        response = await client.post("/api/jobs/", json=sample_job_data)
        assert response.status_code == 401

    async def test_create_job_invalid_data(self, client: AsyncClient, auth_headers):
        response = await client.post(
            "/api/jobs/",
            json={"title": "AB", "description": "short"},
            headers=auth_headers,
        )
        assert response.status_code == 422


@pytest.mark.asyncio
class TestAnalyticsEndpoints:
    async def test_dashboard(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/analytics/dashboard", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "resumes" in data
        assert "jobs" in data
        assert "matching" in data

    async def test_skills_distribution(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/analytics/skills-distribution", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "top_skills" in data
        assert "categories" in data

    async def test_experience_distribution(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/analytics/experience-distribution", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "by_level" in data
        assert "by_range" in data

    async def test_dashboard_no_auth(self, client: AsyncClient):
        response = await client.get("/api/analytics/dashboard")
        assert response.status_code == 401
