import logging
from typing import Dict, Optional
from anthropic import Anthropic

logger = logging.getLogger(__name__)


class DockerfileGenerator:
    """Generate Dockerfiles using Claude API"""

    def __init__(self, api_key: Optional[str] = None):
        self.client = Anthropic(api_key=api_key)
        self.model = "claude-3-5-sonnet-20241022"

    def generate(self, analysis: Dict) -> str:
        """
        Generate a Dockerfile based on repository analysis
        
        Args:
            analysis: Repository analysis dictionary
            
        Returns:
            Generated Dockerfile content
        """
        language = analysis.get("language", "unknown")
        framework = analysis.get("framework")
        entry_point = analysis.get("entry_point")
        port = analysis.get("port", 8000)
        dependencies_file = analysis.get("dependencies_file")
        build_commands = analysis.get("build_commands", [])
        run_command = analysis.get("run_command")

        prompt = f"""You are a Docker expert. Generate a production-ready Dockerfile based on this repository analysis.

Repository Details:
- Language: {language}
- Framework: {framework or "None"}
- Entry Point: {entry_point or "None"}
- Application Port: {port}
- Dependencies File: {dependencies_file or "None"}
- Build Commands: {', '.join(build_commands) if build_commands else "None"}
- Run Command: {run_command or "None"}

Requirements for the Dockerfile:
1. Use appropriate base image for {language}
2. Set working directory to /app
3. Copy only necessary files
4. Install dependencies properly
5. Expose port {port}
6. Include health check if possible
7. Use non-root user for security
8. Optimize for caching with proper layer ordering
9. Include CMD or ENTRYPOINT to run the application
10. Keep image size minimal (multi-stage build if beneficial)

Generate ONLY the Dockerfile content. Do not include any explanations or markdown code blocks. Start directly with FROM.

Consider:
- Language-specific best practices
- Framework-specific optimizations
- Production readiness
- Security best practices
- Layer caching optimization

Output format: Plain Dockerfile content starting with FROM instruction."""

        logger.info(f"Generating Dockerfile for {language} project")
        
        message = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        dockerfile_content = message.content[0].text.strip()
        
        # Clean up markdown code blocks if present
        if dockerfile_content.startswith("```"):
            dockerfile_content = "\n".join(
                dockerfile_content.split("\n")[1:-1]
            ).strip()

        logger.info("Dockerfile generated successfully")
        return dockerfile_content

    def analyze_error_and_suggest_fix(self, error: str, analysis: Dict) -> str:
        """
        Analyze build error and suggest fixes
        
        Args:
            error: Docker build error message
            analysis: Repository analysis
            
        Returns:
            Corrected Dockerfile
        """
        language = analysis.get("language", "unknown")
        framework = analysis.get("framework")

        prompt = f"""You are a Docker expert debugging build failures.

The following Dockerfile build failed with this error:
{error}

Repository:
- Language: {language}
- Framework: {framework}

Analyze the error and generate a corrected Dockerfile that would fix this issue.
Consider:
1. Missing dependencies
2. Wrong base image
3. Incorrect build steps
4. Path issues
5. Permission problems
6. Missing files

Output ONLY the corrected Dockerfile content starting with FROM. No explanations."""

        logger.info("Analyzing build error and generating fix")
        
        message = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        dockerfile_content = message.content[0].text.strip()
        
        # Clean up markdown if present
        if dockerfile_content.startswith("```"):
            dockerfile_content = "\n".join(
                dockerfile_content.split("\n")[1:-1]
            ).strip()

        logger.info("Error analysis and fix generated")
        return dockerfile_content
