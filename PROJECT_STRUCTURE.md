# Project Structure & File Guide

## 📁 Complete Project Layout

```
dockerforge/
├── 📄 README.md                 # Main project documentation
├── 📄 QUICKSTART.md             # 5-minute quick start guide
├── 📄 ARCHITECTURE.md           # Deep dive into system design
├── 📄 CONTRIBUTING.md           # Contribution guidelines
├── 📄 GITHUB_SETUP.md           # GitHub submission guide
├── 📄 LICENSE                   # MIT License
├── 📄 .gitignore               # Git ignore patterns
├── 📄 .env.example             # Environment variables template
│
├── 📂 backend/                  # Python FastAPI Backend
│   ├── 📄 app.py               # Main FastAPI application
│   ├── 📄 models.py            # Pydantic data models
│   ├── 📄 requirements.txt      # Python dependencies
│   ├── 📄 Dockerfile           # Backend container image
│   │
│   ├── 📂 agents/              # AI/Generation components
│   │   ├── 📄 __init__.py
│   │   ├── 📄 analyzer.py      # Repository analysis engine
│   │   └── 📄 dockerfile_gen.py # Claude-based generation
│   │
│   └── 📂 utils/               # Utility modules
│       ├── 📄 __init__.py
│       ├── 📄 git_handler.py   # Git operations
│       └── 📄 docker_utils.py  # Docker daemon interaction
│
├── 📂 frontend/                 # React + Vite Frontend
│   ├── 📄 package.json         # Node.js dependencies
│   ├── 📄 vite.config.js       # Vite configuration
│   ├── 📄 index.html           # HTML entry point
│   ├── 📄 Dockerfile           # Frontend container image
│   │
│   └── 📂 src/                 # React source code
│       ├── 📄 main.jsx         # React entry point
│       ├── 📄 App.jsx          # Main React component
│       ├── 📄 App.css          # Application styling
│       ├── 📄 index.css        # Global styles
│       │
│       ├── 📂 components/      # Reusable components
│       │   └── (future components)
│       │
│       └── 📂 services/        # API services
│           └── (future services)
│
├── 📄 docker-compose.yml        # Orchestration for both services
└── 📄 setup.sh                 # Automated setup script

Total: 28+ files
Structure: Full-stack application ready for deployment
```

## 📋 File Descriptions

### Root Level Files

| File | Purpose |
|------|---------|
| `README.md` | Complete project documentation with architecture, features, setup |
| `QUICKSTART.md` | 5-minute guide to get started immediately |
| `ARCHITECTURE.md` | Detailed technical architecture and workflow documentation |
| `CONTRIBUTING.md` | Guidelines for contributors and development |
| `GITHUB_SETUP.md` | Instructions for submitting to GitHub |
| `LICENSE` | MIT License for the project |
| `.gitignore` | Files to exclude from version control |
| `.env.example` | Template for environment variables |
| `docker-compose.yml` | Docker Compose configuration for both services |
| `setup.sh` | Automated setup script for development |

### Backend Files (`backend/`)

| File | Purpose |
|------|---------|
| `app.py` | **Main Application** - FastAPI app with orchestration logic |
| `models.py` | **Data Models** - Pydantic models for type safety |
| `requirements.txt` | **Dependencies** - All Python packages needed |
| `Dockerfile` | **Container** - Instructions to build backend image |

### Backend Agents (`backend/agents/`)

| File | Purpose |
|------|---------|
| `analyzer.py` | **RepositoryAnalyzer** class for code analysis |
| `dockerfile_gen.py` | **DockerfileGenerator** class with Claude integration |
| `__init__.py` | Package initialization |

### Backend Utils (`backend/utils/`)

| File | Purpose |
|------|---------|
| `git_handler.py` | **GitHandler** class for Git operations |
| `docker_utils.py` | **DockerHandler** class for Docker operations |
| `__init__.py` | Package initialization |

### Frontend Files (`frontend/`)

| File | Purpose |
|------|---------|
| `package.json` | **Dependencies** - Node.js packages |
| `vite.config.js` | **Config** - Vite build configuration |
| `index.html` | **HTML** - Main HTML file |
| `Dockerfile` | **Container** - Instructions to build frontend |

### Frontend Source (`frontend/src/`)

| File | Purpose |
|------|---------|
| `main.jsx` | **Entry Point** - React app initialization |
| `App.jsx` | **Main Component** - Root React component |
| `App.css` | **Styling** - Component-specific styles |
| `index.css` | **Global Styles** - Application-wide CSS |

## 🔧 Configuration Files

### docker-compose.yml
Orchestrates backend and frontend services:
- Networking between containers
- Port mappings (3000, 8000)
- Health checks
- Volume mounting for Docker socket
- Environment variable passing

### Dockerfile (Backend)
- Based on `python:3.11-slim`
- Installs system dependencies (git, curl)
- Installs Python packages from requirements.txt
- Exposes port 8000
- Runs with health check
- CMD: uvicorn server

### Dockerfile (Frontend)
- Multi-stage build process
- Node 20 Alpine for building
- Node 20 Alpine with serve for production
- Exposes port 3000
- Health check included

## 📦 Dependencies

### Backend Python Packages
```
fastapi==0.104.1           # Web framework
uvicorn==0.24.0           # ASGI server
pydantic==2.5.0           # Data validation
GitPython==3.1.40         # Git operations
anthropic==0.7.8          # Claude API
docker==7.0.0             # Docker SDK
aiohttp==3.9.1            # Async HTTP
requests==2.31.0          # HTTP library
python-dotenv==1.0.0      # .env loading
```

### Frontend Node Packages
```
react==18.2.0             # UI framework
react-dom==18.2.0         # React DOM
axios==1.6.2              # HTTP client
vite==5.0.0               # Build tool
@vitejs/plugin-react      # Vite React plugin
```

## 🎯 Key Classes & Functions

### Repository Analysis Flow
```
RepositoryAnalyzer
├─ __init__(repo_path)
├─ analyze() → Dict[detection results]
├─ _detect_language() → str
├─ _detect_framework() → Optional[str]
├─ _find_entry_point() → Optional[str]
├─ _detect_port() → Optional[int]
├─ _find_dependencies_file() → Optional[str]
├─ _detect_build_commands() → List[str]
├─ _detect_run_command() → Optional[str]
└─ _get_file_structure() → Dict
```

### Dockerfile Generation Flow
```
DockerfileGenerator
├─ __init__(api_key)
├─ generate(analysis: Dict) → str
└─ analyze_error_and_suggest_fix(error, analysis) → str
```

### Docker Operations
```
DockerHandler
├─ __init__()
├─ build_image(path, tag) → Tuple[bool, str, str]
├─ run_container(tag, timeout) → Tuple[bool, str, str]
├─ cleanup_image(tag) → None
└─ check_docker_daemon() → bool
```

### FastAPI Endpoints
```
GET /health
├─ Returns: Service status and Docker availability

POST /generate
├─ Input: {repo_url, branch}
├─ Process: Full orchestration pipeline
└─ Output: {status, dockerfile_content, retry_count, ...}
```

## 🚀 Execution Flow

1. User visits http://localhost:3000
2. User enters GitHub URL in form
3. Frontend sends POST request to http://localhost:8000/generate
4. Backend orchestrates:
   a. Clone repository (GitHandler)
   b. Analyze codebase (RepositoryAnalyzer)
   c. Generate Dockerfile (DockerfileGenerator)
   d. Build image (DockerHandler)
   e. Handle errors with retries (Claude re-generation)
   f. Verify container runs (DockerHandler)
5. Response returned to frontend
6. User sees Dockerfile and can download/copy

## 🔐 Security Considerations

- **API Keys**: Stored in .env, not in code
- **Temporary Files**: Cleaned up automatically
- **Docker Images**: Removed after verification
- **Public Repos Only**: No authentication currently
- **Input Validation**: Pydantic models validate all inputs
- **Error Messages**: Don't expose internal paths

## 📈 Scalability Notes

Current implementation is optimized for:
- Single-container per request
- Repository size up to 500MB
- Build time under 30 seconds
- Sequential processing

For production scaling:
- Add job queue (Celery/RQ)
- Implement caching layer
- Use distributed Docker daemon
- Add database for results history

---

**Total Files**: 28+
**Total Lines of Code**: ~2,500 (production-ready)
**Documentation**: Comprehensive (README, QUICKSTART, ARCHITECTURE, guides)
**Test Coverage**: Ready for integration tests

