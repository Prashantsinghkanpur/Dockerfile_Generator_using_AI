# ARCHITECTURE.md

## System Architecture Deep Dive

### 1. High-Level Flow

```
┌────────────────────────────────────────────────────────────────────┐
│                        User Interface Layer                         │
│                     (React Frontend - Port 3000)                    │
└────────────────────────┬─────────────────────────────────────────┘
                         │ HTTP/REST
                         ↓
┌────────────────────────────────────────────────────────────────────┐
│                      API Gateway Layer                              │
│                   (FastAPI Backend - Port 8000)                    │
├────────────────────────────────────────────────────────────────────┤
│  POST /generate  →  DockerfileGenerationRequest                   │
│  GET /health     →  HealthCheckResponse                           │
└────────────────────────┬─────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         ↓               ↓               ↓
    ┌─────────┐  ┌──────────────┐  ┌──────────────┐
    │ Git     │  │ Dockerfile   │  │ Docker       │
    │ Handler │  │ Generator    │  │ Handler      │
    └────┬────┘  └──────┬───────┘  └──────┬───────┘
         │               │                  │
         ↓               ↓                  ↓
    [GitHub]     [Claude API]      [Docker Daemon]
```

### 2. Component Responsibilities

#### A. Frontend (React + Vite)
**Location**: `/frontend`
**Responsibilities**:
- User input collection (repo URL, branch)
- Real-time status updates
- Result display and formatting
- Dockerfile download/copy functionality

**Key Files**:
- `App.jsx`: Main component with form and result display
- `App.css`: Styling with CSS variables for theming
- `package.json`: Dependencies and build config
- `vite.config.js`: Vite configuration with dev proxy

#### B. Backend API (FastAPI)
**Location**: `/backend/app.py`
**Responsibilities**:
- HTTP endpoint management
- Request validation (Pydantic models)
- Orchestration of the generation pipeline
- Error handling and logging
- Health checks

**Key Endpoints**:
```
POST /generate
├─ Input: {repo_url, branch}
├─ Output: {status, dockerfile_content, error_message, ...}
└─ Process: Orchestrates entire workflow

GET /health
├─ Input: None
├─ Output: {status, service, docker_available}
└─ Process: Service health check
```

#### C. Repository Analyzer
**Location**: `/backend/agents/analyzer.py`
**Class**: `RepositoryAnalyzer`
**Responsibilities**:
- Clone GitHub repositories
- Detect programming language
- Identify framework/libraries
- Find entry points and dependencies
- Analyze build requirements
- Generate file structure summary

**Detection Methods**:
1. **Language Detection**
   - File extension matching (.py, .js, .java, etc.)
   - Package file presence (requirements.txt, package.json, etc.)
   - Scoring system to identify primary language

2. **Framework Detection**
   - Search for import statements
   - Check for framework-specific files
   - Priority ranking by confidence

3. **Port Detection**
   - Heuristic scanning of code files
   - Look for common patterns (PORT=, listen, :8000)
   - Language-specific defaults as fallback

#### D. Dockerfile Generator
**Location**: `/backend/agents/dockerfile_gen.py`
**Class**: `DockerfileGenerator`
**Responsibilities**:
- Communicate with Claude API
- Generate optimized Dockerfiles
- Analyze and learn from build errors
- Implement retry-safe generation

**Claude Integration**:
- Model: `claude-3-5-sonnet-20241022`
- Max tokens: 2048 (sufficient for Dockerfile)
- Prompt engineering for context-aware generation

**Generation Prompts**:
1. **Initial Generation**: Provides full analysis context
2. **Error-Based Regeneration**: Includes error message and previous attempt

#### E. Docker Handler
**Location**: `/backend/utils/docker_utils.py`
**Class**: `DockerHandler`
**Responsibilities**:
- Docker image building
- Container execution and verification
- Image cleanup
- Docker daemon health check

**Operations**:
```python
build_image(dockerfile_path, tag)
├─ Executes: docker build
├─ Captures: build logs
└─ Returns: (success, output, error)

run_container(tag, timeout)
├─ Executes: docker run
├─ Captures: container output
└─ Returns: (success, output, error)

cleanup_image(tag)
├─ Removes: Docker image
└─ Handles: Image not found gracefully
```

#### F. Git Handler
**Location**: `/backend/utils/git_handler.py`
**Class**: `GitHandler`
**Responsibilities**:
- Clone repositories securely
- Manage temporary directories
- Cleanup cloned repositories
- Handle Git errors gracefully

**Features**:
- Shallow cloning (--depth 1) for performance
- Automatic directory cleanup
- Error handling for network issues

### 3. Data Models

**Request/Response Models** (`/backend/models.py`):
```python
DockerfileGenerationRequest
├─ repo_url: str (GitHub URL)
└─ branch: str (Git branch)

DockerfileGenerationResponse
├─ status: str ('success', 'failed', etc.)
├─ dockerfile_content: str (Generated Dockerfile)
├─ error_message: str (If failed)
├─ retry_count: int (Number of retries attempted)
├─ build_output: str (Docker build logs)
├─ container_verified: bool (Did container start?)
└─ generation_time: float (Total time in seconds)

RepositoryAnalysis
├─ repo_url: str
├─ language: str
├─ framework: str
├─ entry_point: str
├─ port: int
├─ dependencies_file: str
├─ build_commands: List[str]
├─ run_command: str
├─ files_structure: dict
└─ (analysis metadata)
```

### 4. Workflow - Step by Step

#### Step 1: Repository Analysis (0-5 seconds)
```
Input: GitHub URL
  ↓
[GitHandler.clone_repository()]
  - Clone repo to /tmp/dockerforge_<repo>_<id>
  - Use shallow clone (--depth 1)
  ↓
[RepositoryAnalyzer.analyze()]
  - Detect language: scan for .py, .js, etc.
  - Detect framework: search imports and files
  - Find entry point: look in common locations
  - Detect port: heuristic parsing of code
  - Build commands: language-specific defaults
  - Run command: framework-specific exec
  ↓
Output: RepositoryAnalysis object
```

#### Step 2: Dockerfile Generation (2-5 seconds)
```
Input: RepositoryAnalysis
  ↓
[DockerfileGenerator.generate()]
  - Prepare prompt with analysis context
  - Call Claude API
  - Clean up markdown if present
  ↓
Output: Dockerfile content (string)
```

#### Step 3: Docker Build (5-20 seconds)
```
Input: Dockerfile content + repo path
  ↓
[Write Dockerfile to repo root]
  ↓
[DockerHandler.build_image()]
  - Execute: docker build . -t dockerforge:test
  - Stream output in real-time
  - Capture logs and errors
  ↓
Build Success? → Proceed to Step 5
         ↓
Build Failed? → Proceed to Step 4
```

#### Step 4: Error Analysis & Retry (if needed)
```
Input: Build error + previous attempt
  ↓
[DockerfileGenerator.analyze_error_and_suggest_fix()]
  - Create error analysis prompt
  - Send to Claude with context
  - Get corrected Dockerfile
  ↓
Retry Counter < 3? → Go back to Step 3
         ↓
Retry Counter >= 3? → Proceed to Step 5 (with error)
```

#### Step 5: Verification (10-15 seconds)
```
Input: Built Docker image
  ↓
[DockerHandler.run_container()]
  - Execute: docker run <image>
  - Wait for startup (timeout 10s)
  - Capture output
  ↓
Container Started? → Success ✅
         ↓
Container Failed? → Verification failed ⚠️
```

#### Step 6: Response
```
Return: DockerfileGenerationResponse with:
- Generated Dockerfile content
- Build status and logs
- Container verification result
- Retry count
- Total generation time
```

### 5. Error Handling & Retry Logic

```
Attempt 1: Generate → Build → Failed
  Error: "python3: not found"
         ↓
         [Analyze Error]
         ↓
         Generate new Dockerfile with correct base image
         ↓
Attempt 2: Generate → Build → Failed
  Error: "pip command not found"
         ↓
         [Analyze Error]
         ↓
         Generate new Dockerfile with pip installation
         ↓
Attempt 3: Generate → Build → Success ✅
         ↓
Proceed to verification
```

### 6. Security Considerations

1. **API Key Management**
   - Stored in .env (not committed)
   - Passed via environment variable to Docker
   - Never logged or exposed

2. **Docker Daemon Access**
   - Mounted from host: `/var/run/docker.sock`
   - Required for build/run operations
   - Standard Docker pattern

3. **Repository Cloning**
   - Only supports public repositories
   - Cloning to isolated temp directories
   - Automatic cleanup after analysis

4. **Image Cleanup**
   - Generated images tagged as `dockerforge:test`
   - Cleaned up after verification
   - Prevents disk space leaks

### 7. Performance Optimizations

1. **Shallow Cloning**
   - `--depth 1` for Git clone
   - Reduces network overhead

2. **Multi-stage Docker Build**
   - Frontend uses builder pattern
   - Reduces final image size

3. **Prompt Caching**
   - Future enhancement: Cache frequently used analyses
   - Could reduce API calls by 20-30%

4. **Parallel Processing**
   - FastAPI uses async/await
   - Handles multiple requests concurrently

### 8. Deployment Architecture

```
┌─────────────────────────────────────────┐
│         Docker Compose (Local)           │
├──────────────────┬──────────────────────┤
│   Frontend       │     Backend          │
│   Container      │     Container        │
│   (Node.js)      │     (Python)         │
└──────────────────┴──────────────────────┘
         ↓                      ↓
    Port 3000              Port 8000
         
         ↓ (same network)
    
   ┌─────────────────┐
   │  Docker Socket  │
   │ (for building)  │
   └─────────────────┘
```

---

For more details, see [README.md](README.md)

