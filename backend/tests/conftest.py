import asyncio
import os
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.user import User

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "sqlite+aiosqlite:///./test.db",
)

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
test_session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with test_session_factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    user = User(
        email="test@example.com",
        hashed_password=hash_password("testpassword123"),
        full_name="Test User",
        is_active=True,
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def auth_headers(test_user: User) -> dict:
    token = create_access_token(subject=test_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_resume_text() -> str:
    return """
John Smith
john.smith@email.com
+1 (555) 123-4567

SUMMARY
Experienced Software Engineer with 8+ years of experience in building scalable web applications.
Proficient in Python, JavaScript, and cloud technologies.

EXPERIENCE

Senior Software Engineer
Google - Mountain View, CA
January 2020 - Present
- Led development of microservices architecture serving 10M+ users
- Implemented CI/CD pipelines using GitHub Actions and Docker
- Mentored team of 5 junior developers

Software Engineer
Amazon - Seattle, WA
June 2016 - December 2019
- Developed REST APIs using Python and FastAPI
- Built real-time data processing pipelines with Apache Kafka
- Improved system performance by 40% through query optimization

EDUCATION

Master of Science in Computer Science
Stanford University
2014 - 2016
GPA: 3.9/4.0

Bachelor of Science in Computer Science
MIT
2010 - 2014

SKILLS
Python, JavaScript, TypeScript, React, FastAPI, Django, PostgreSQL, MongoDB,
Docker, Kubernetes, AWS, GCP, CI/CD, Git, Agile, Microservices

CERTIFICATIONS
AWS Certified Solutions Architect
Certified Scrum Master
"""


@pytest.fixture
def sample_job_data() -> dict:
    return {
        "title": "Senior Software Engineer",
        "company": "TechCorp",
        "description": (
            "We are looking for a Senior Software Engineer to join our team. "
            "The ideal candidate has experience building scalable web applications "
            "and microservices. You will work on cloud-native solutions using "
            "modern technologies."
        ),
        "required_skills": ["Python", "React", "PostgreSQL", "Docker", "AWS"],
        "preferred_skills": ["Kubernetes", "FastAPI", "TypeScript"],
        "min_experience_years": 5,
        "max_experience_years": 12,
        "experience_level": "senior",
        "required_education": "Bachelor in Computer Science",
        "required_certifications": ["AWS Certified Solutions Architect"],
        "responsibilities": [
            "Design and implement scalable microservices",
            "Lead code reviews and mentor junior engineers",
            "Collaborate with product team on feature specifications",
        ],
    }
