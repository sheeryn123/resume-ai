# Resume AI - Intelligent Recruitment Analysis Platform

Parse resumes, extract structured data, match candidates to job descriptions, rank them, and detect bias.

## Features

- **Resume Parsing**: Extract structured data from PDF/DOCX using custom SpaCy NER
- **JD Matching**: Semantic matching with sentence-transformers
- **Candidate Ranking**: Weighted scoring with configurable rubrics
- **Bias Detection**: Name/gender/age anonymization with fairness metrics
- **Bulk Upload**: Process multiple resumes via ZIP upload
- **Analytics Dashboard**: Visual insights into hiring pipeline

## Tech Stack

- **Backend**: FastAPI, PostgreSQL, Celery, Redis
- **NLP**: SpaCy, sentence-transformers
- **Frontend**: React, TailwindCSS, Zustand
- **Infrastructure**: Docker Compose, GitHub Actions

## Quick Start

```bash
cp .env.example .env
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Development

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Tests
```bash
cd backend
pytest -v
```
