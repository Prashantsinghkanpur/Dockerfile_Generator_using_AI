import os
import logging
import time
import tempfile
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from typing import Optional

from models import DockerfileGenerationRequest, DockerfileGenerationResponse
from agents import RepositoryAnalyzer, DockerfileGenerator
from utils import GitHandler, DockerHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global handlers
git_handler = None
docker_handler = None
dockerfile_generator = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    global git_handler, docker_handler, dockerfile_generator
    
    logger.info("Starting DockerForge application")
    
    # Initialize handlers
    git_handler = GitHandler()
    docker_handler = DockerHandler()
    dockerfile_generator = DockerfileGenerator(api_key=os.getenv("ANTHROPIC_API_KEY"))
    
    # Check Docker daemon
    if not docker_handler.check_docker_daemon():
        logger.warning("Docker daemon is not running")
    
    yield
    
    # Cleanup
    logger.info("Shutting down DockerForge application")
    if git_handler:
        git_handler.cleanup()


# Create FastAPI app
app = FastAPI(
    title="DockerForge",
    description="AI-Powered Dockerfile Generator",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "DockerForge",
        "docker_available": docker_handler.check_docker_daemon() if docker_handler else False
    }


@app.post("/generate", response_model=DockerfileGenerationResponse)
async def generate_dockerfile(request: DockerfileGenerationRequest):
    """
    Main endpoint to generate and verify a working Dockerfile
    
    Flow:
    1. Clone repository
    2. Analyze codebase
    3. Generate Dockerfile using Claude
    4. Build Docker image (with retry logic)
    5. Run container to verify
    6. Return final Dockerfile
    """
    start_time = time.time()
    max_retries = 3
    current_retry = 0
    
    try:
        # Validate input
        if not request.repo_url:
            raise HTTPException(status_code=400, detail="repo_url is required")
        
        if not request.repo_url.startswith(("http://", "https://", "git@")):
            raise HTTPException(status_code=400, detail="Invalid repository URL")
        
        logger.info(f"Processing: {request.repo_url}")
        
        # Step 1: Clone repository
        logger.info("Step 1: Cloning repository")
        try:
            repo_path = git_handler.clone_repository(request.repo_url, request.branch)
        except Exception as e:
            logger.error(f"Failed to clone repository: {e}")
            raise HTTPException(status_code=400, detail=f"Failed to clone repository: {str(e)}")
        
        # Step 2: Analyze repository
        logger.info("Step 2: Analyzing repository")
        analyzer = RepositoryAnalyzer(repo_path)
        analysis = analyzer.analyze()
        
        # Step 3-5: Generate and build with retries
        dockerfile_content = None
        build_output = ""
        error_message = None
        
        for attempt in range(max_retries):
            current_retry = attempt
            logger.info(f"Attempt {attempt + 1}/{max_retries}")
            
            try:
                # Generate Dockerfile
                if dockerfile_content is None:
                    logger.info("Step 3: Generating Dockerfile with Claude")
                    dockerfile_content = dockerfile_generator.generate(analysis)
                else:
                    logger.info(f"Step 3.{attempt + 1}: Regenerating Dockerfile based on error")
                    dockerfile_content = dockerfile_generator.analyze_error_and_suggest_fix(
                        error_message,
                        analysis
                    )
                
                # Write Dockerfile to repo
                dockerfile_path = os.path.join(repo_path, "Dockerfile")
                with open(dockerfile_path, "w") as f:
                    f.write(dockerfile_content)
                logger.info(f"Dockerfile written to {dockerfile_path}")
                
                # Step 4: Build Docker image
                logger.info(f"Step 4: Building Docker image (attempt {attempt + 1})")
                success, output, error = docker_handler.build_image(repo_path, tag="dockerforge:test")
                build_output = output
                
                if success:
                    logger.info("Build successful!")
                    
                    # Step 5: Run container to verify
                    logger.info("Step 5: Verifying container startup")
                    run_success, run_output, run_error = docker_handler.run_container("dockerforge:test")
                    
                    generation_time = time.time() - start_time
                    
                    # Cleanup image
                    docker_handler.cleanup_image("dockerforge:test")
                    
                    return DockerfileGenerationResponse(
                        status="success",
                        dockerfile_content=dockerfile_content,
                        error_message=None,
                        retry_count=current_retry,
                        build_output=build_output,
                        container_verified=run_success,
                        generation_time=generation_time
                    )
                else:
                    # Build failed, prepare for retry
                    error_message = f"Build attempt {attempt + 1} failed: {error}\n\nOutput:\n{output}"
                    logger.warning(f"Build failed: {error_message}")
                    
                    if attempt < max_retries - 1:
                        logger.info(f"Retrying (attempt {attempt + 2}/{max_retries})")
                        continue
                    else:
                        # Last attempt failed
                        logger.error(f"All {max_retries} attempts failed")
                        raise Exception(error_message)
                        
            except Exception as e:
                logger.error(f"Error during attempt {attempt + 1}: {e}")
                error_message = str(e)
                
                if attempt == max_retries - 1:
                    # Last attempt
                    generation_time = time.time() - start_time
                    return DockerfileGenerationResponse(
                        status="failed",
                        dockerfile_content=dockerfile_content,
                        error_message=error_message,
                        retry_count=current_retry,
                        build_output=build_output,
                        container_verified=False,
                        generation_time=generation_time
                    )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        generation_time = time.time() - start_time
        raise HTTPException(
            status_code=500,
            detail=f"Internal error: {str(e)}"
        )
    finally:
        # Cleanup
        if git_handler and request.repo_url:
            git_handler.cleanup(request.repo_url)


@app.get("/")
async def root():
    """Serve frontend"""
    return {"message": "DockerForge API - Use POST /generate to create Dockerfiles"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
