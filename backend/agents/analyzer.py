import os
import logging
from pathlib import Path
from typing import Dict, List, Optional, Set
import json

logger = logging.getLogger(__name__)


class RepositoryAnalyzer:
    """Analyzes repository structure and detects language/framework"""

    LANGUAGE_INDICATORS = {
        "python": ["*.py", "requirements.txt", "setup.py", "pyproject.toml", "Pipfile"],
        "javascript": ["*.js", "*.jsx", "package.json", "yarn.lock"],
        "typescript": ["*.ts", "*.tsx", "package.json", "tsconfig.json"],
        "java": ["*.java", "pom.xml", "build.gradle", "build.gradle.kts"],
        "go": ["*.go", "go.mod", "go.sum"],
        "rust": ["*.rs", "Cargo.toml", "Cargo.lock"],
        "dotnet": ["*.cs", "*.csproj", "*.sln"],
        "ruby": ["*.rb", "Gemfile", "Rakefile"],
        "php": ["*.php", "composer.json"],
    }

    FRAMEWORK_INDICATORS = {
        "fastapi": ["fastapi", "from fastapi"],
        "flask": ["flask", "from flask"],
        "django": ["django", "from django"],
        "spring-boot": ["spring-boot", "org.springframework.boot"],
        "express": ["express", "require('express')"],
        "nextjs": ["next", "next.config"],
        "react": ["react", "from 'react'"],
        "angular": ["@angular"],
        "vue": ["vue"],
        "dotnet": ["Microsoft.AspNetCore"],
        "rails": ["rails"],
    }

    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path)
        self.analysis: Dict = {}

    def analyze(self) -> Dict:
        """Run full analysis on repository"""
        logger.info(f"Analyzing repository at {self.repo_path}")

        self.analysis = {
            "language": self._detect_language(),
            "framework": self._detect_framework(),
            "entry_point": self._find_entry_point(),
            "port": self._detect_port(),
            "dependencies_file": self._find_dependencies_file(),
            "build_commands": self._detect_build_commands(),
            "run_command": self._detect_run_command(),
            "files_structure": self._get_file_structure(),
            "has_dockerfile": self._check_dockerfile_exists(),
            "has_docker_compose": self._check_docker_compose_exists(),
        }

        logger.info(f"Analysis complete: {json.dumps({k: v for k, v in self.analysis.items() if k != 'files_structure'}, indent=2)}")
        return self.analysis

    def _detect_language(self) -> str:
        """Detect primary language of repository"""
        language_scores = {lang: 0 for lang in self.LANGUAGE_INDICATORS.keys()}

        for lang, indicators in self.LANGUAGE_INDICATORS.items():
            for indicator in indicators:
                if "*" in indicator:
                    # File extension pattern
                    ext = indicator.replace("*", "")
                    language_scores[lang] += sum(1 for _ in self.repo_path.rglob(f"*{ext}"))
                else:
                    # Exact filename
                    if (self.repo_path / indicator).exists():
                        language_scores[lang] += 10

        detected = max(language_scores, key=language_scores.get)
        return detected if language_scores[detected] > 0 else "unknown"

    def _detect_framework(self) -> Optional[str]:
        """Detect framework based on files and imports"""
        # Check common files
        for framework, indicators in self.FRAMEWORK_INDICATORS.items():
            for indicator in indicators:
                # Check in key files
                for file_path in self.repo_path.rglob("*"):
                    if file_path.is_file() and file_path.suffix in [".py", ".js", ".ts", ".java"]:
                        try:
                            content = file_path.read_text(errors="ignore")
                            if indicator.lower() in content.lower():
                                return framework
                        except:
                            pass

        return None

    def _find_entry_point(self) -> Optional[str]:
        """Find main entry point file"""
        entry_candidates = {
            "python": ["main.py", "app.py", "wsgi.py", "run.py"],
            "javascript": ["index.js", "app.js", "server.js", "src/index.js"],
            "typescript": ["index.ts", "app.ts", "server.ts", "src/index.ts"],
            "java": ["Main.java", "Application.java"],
            "go": ["main.go"],
            "rust": ["main.rs"],
        }

        language = self.analysis.get("language", "unknown")
        candidates = entry_candidates.get(language, [])

        for candidate in candidates:
            if (self.repo_path / candidate).exists():
                return candidate

        # Fallback: look in src directory
        src_files = list((self.repo_path / "src").glob("*.{py,js,ts,java}")) if (self.repo_path / "src").exists() else []
        if src_files:
            return f"src/{src_files[0].name}"

        return None

    def _detect_port(self) -> Optional[int]:
        """Try to detect application port from files"""
        port_patterns = [
            "port",
            "PORT",
            "listen",
            "8000",
            "8080",
            "3000",
            "5000",
            "3001",
        ]

        for file_path in self.repo_path.rglob("*"):
            if file_path.is_file() and file_path.suffix in [".py", ".js", ".ts", ".java", ".go"]:
                try:
                    content = file_path.read_text(errors="ignore")
                    for pattern in port_patterns:
                        if pattern in content:
                            # Try to extract port number
                            for line in content.split("\n"):
                                if pattern in line:
                                    for word in line.split():
                                        try:
                                            port = int(word)
                                            if 3000 <= port <= 9999:
                                                return port
                                        except:
                                            pass
                except:
                    pass

        # Default ports by language
        defaults = {
            "python": 8000,
            "javascript": 3000,
            "java": 8080,
            "go": 8000,
        }
        return defaults.get(self.analysis.get("language"), 8000)

    def _find_dependencies_file(self) -> Optional[str]:
        """Find package/dependency file"""
        candidates = [
            "requirements.txt",
            "setup.py",
            "pyproject.toml",
            "package.json",
            "pom.xml",
            "build.gradle",
            "go.mod",
            "Cargo.toml",
            "Gemfile",
            "composer.json",
        ]

        for candidate in candidates:
            if (self.repo_path / candidate).exists():
                return candidate

        return None

    def _detect_build_commands(self) -> List[str]:
        """Detect build commands for the project"""
        language = self.analysis.get("language", "unknown")
        framework = self.analysis.get("framework")

        commands = {
            "python": ["pip install -r requirements.txt"] if (self.repo_path / "requirements.txt").exists() else [],
            "javascript": ["npm install"],
            "typescript": ["npm install", "npm run build"],
            "java": ["mvn clean package"] if (self.repo_path / "pom.xml").exists() else ["gradle build"],
            "go": ["go build"],
            "rust": ["cargo build --release"],
        }

        return commands.get(language, [])

    def _detect_run_command(self) -> Optional[str]:
        """Detect how to run the application"""
        language = self.analysis.get("language", "unknown")
        framework = self.analysis.get("framework")
        entry_point = self.analysis.get("entry_point")

        run_commands = {
            "python": f"python {entry_point}" if entry_point else "python -m uvicorn app:app --host 0.0.0.0",
            "javascript": "npm start",
            "typescript": "npm start",
            "java": "java -jar target/app.jar",
            "go": "./app",
            "rust": "./target/release/app",
        }

        return run_commands.get(language)

    def _get_file_structure(self) -> Dict:
        """Get summary of repository file structure"""
        structure = {
            "total_files": 0,
            "directories": [],
            "key_files": [],
        }

        for item in self.repo_path.iterdir():
            if item.is_dir() and not item.name.startswith("."):
                structure["directories"].append(item.name)
            elif item.is_file():
                structure["total_files"] += 1
                if item.suffix in [".py", ".js", ".ts", ".java", ".go", ".rs"]:
                    structure["key_files"].append(item.name)

        return structure

    def _check_dockerfile_exists(self) -> bool:
        """Check if Dockerfile already exists"""
        return (self.repo_path / "Dockerfile").exists()

    def _check_docker_compose_exists(self) -> bool:
        """Check if docker-compose.yml exists"""
        return (
            (self.repo_path / "docker-compose.yml").exists()
            or (self.repo_path / "docker-compose.yaml").exists()
        )
