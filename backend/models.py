from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class RepositoryAnalysis(BaseModel):
    """Model for repository analysis results"""
    repo_url: str
    language: str
    framework: Optional[str]
    entry_point: Optional[str]
    port: Optional[int]
    dependencies_file: Optional[str]
    build_commands: List[str]
    run_command: Optional[str]
    files_structure: dict


class DockerfileGenerationRequest(BaseModel):
    """Request model for Dockerfile generation"""
    repo_url: str
    branch: Optional[str] = "main"


class DockerfileGenerationResponse(BaseModel):
    """Response model for Dockerfile generation"""
    status: str  # 'success', 'building', 'failed', 'retrying'
    dockerfile_content: Optional[str]
    error_message: Optional[str]
    retry_count: int
    build_output: Optional[str]
    container_verified: bool
    generation_time: Optional[float]


class DockerBuildResult(BaseModel):
    """Result of Docker build operation"""
    success: bool
    output: str
    error: Optional[str]
    image_id: Optional[str]


class DockerRunResult(BaseModel):
    """Result of Docker run operation"""
    success: bool
    output: str
    error: Optional[str]
    container_id: Optional[str]
