# DockerForge

AI-powered Dockerfile generator with self-verification. DockerForge accepts a public GitHub repository URL, clones and analyzes the project, asks Gemini to generate a Dockerfile, builds the image, runs a container, and retries up to 3 times with the captured error when build or startup verification fails.

## Features

- Public GitHub repository input with optional branch selection
- Repository scanning for language, framework, dependency files, entry point, ports, and run commands
- Gemini-powered Dockerfile generation and repair
- Docker build output capture
- Container startup verification with HTTP probing when ports are exposed
- Final Dockerfile, build logs, container logs, retry count, and verification status in the UI

## Architecture

```text
React UI
  |
  | POST /generate
  v
FastAPI backend
  |
  +-- GitHandler clones the repository into temp storage
  +-- RepositoryAnalyzer detects stack details and project structure
  +-- DockerfileGenerator calls Gemini 2.5 Pro
  +-- DockerHandler builds the image and starts a test container
  +-- Retry loop sends build/startup errors back to Gemini, max 3 attempts
  |
  v
Final Dockerfile and logs returned to the UI
```

DockerForge can run as separate frontend/backend services with Docker Compose, or as one combined image from the root `Dockerfile`.

## LLM Provider

This project uses Google's Gemini API via the `google-genai` Python SDK.

Gemini is used for codebase reasoning, Dockerfile generation, and error repair. The retry loop gives Gemini the failed Dockerfile plus the captured Docker build or container startup output so it can make targeted fixes on the next attempt.

## Setup

### Prerequisites

- Docker Desktop or Docker Engine
- Docker Compose
- Gemini API key

Create a `.env` file:

```bash
GEMINI_API_KEY=your_api_key_here
```

### Run With Docker Compose

```bash
docker compose up --build
```

Open:

- Frontend: `http://localhost:3000`
- Backend docs: `http://localhost:8000/docs`

### Run As One Docker Image

Build:

```bash
docker build -t dockerforge .
```

Run on Linux/macOS:

```bash
docker run --rm -p 8000:8000 --env-file .env -v /var/run/docker.sock:/var/run/docker.sock dockerforge
```

Run on Windows PowerShell with Docker Desktop:

```powershell
docker run --rm -p 8000:8000 --env-file .env -v //var/run/docker.sock:/var/run/docker.sock dockerforge
```

Open `http://localhost:8000`.

## Local Development

Backend:

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

## API

Generate and verify a Dockerfile:

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"repo_url":"https://github.com/user/repo","branch":"main"}'
```

Response includes:

- `dockerfile_content`
- `build_output`
- `container_output`
- `retry_count`
- `container_verified`
- `generation_time`

## Known Limitations

- Private repositories are not supported.
- Repositories that need databases, queues, external credentials, or multiple services may require a `docker-compose.yml` after generation.
- Container response probing only works when the generated image exposes or maps a port; otherwise DockerForge verifies that the container starts and remains running.
- Very large repositories can be slow to clone and analyze.
- Generated Dockerfiles should still be reviewed before production use.

## Submission Checklist

- Push this repository to GitHub.
- Include the root `Dockerfile`, `backend/Dockerfile`, `frontend/Dockerfile`, and `docker-compose.yml`.
- Record a 2-3 minute screen recording showing DockerForge running against the medium-level test repository.
- Submit the GitHub repository link and video link.
