import os
import shutil
import tempfile
import logging
from pathlib import Path
from typing import Dict, List, Optional
from git import Repo
from git.exc import GitCommandError

logger = logging.getLogger(__name__)


class GitHandler:
    """Handles Git repository operations"""

    def __init__(self, temp_dir: Optional[str] = None):
        self.temp_dir = temp_dir or tempfile.gettempdir()
        self.cloned_repos: Dict[str, str] = {}

    def clone_repository(self, repo_url: str, branch: str = "main") -> str:
        """Clone a GitHub repository to a temporary directory.

        Many repositories do not use `main`. This function attempts to clone in
        this order:
          1) requested branch
          2) `master`
          3) remote default branch (omit `branch`)
        """
        try:
            # Extract repo name from URL
            repo_name = repo_url.rstrip("/").split("/")[-1].replace(".git", "")
            repo_path = os.path.join(self.temp_dir, f"dockerforge_{repo_name}_{id(self)}")

            # Remove if already exists
            if os.path.exists(repo_path):
                shutil.rmtree(repo_path)

            def _try_clone(target_branch: Optional[str]) -> None:
                if target_branch:
                    Repo.clone_from(repo_url, repo_path, branch=target_branch, depth=1)
                else:
                    # Let git use remote HEAD/default branch
                    Repo.clone_from(repo_url, repo_path, depth=1)

            logger.info(f"Cloning {repo_url} to {repo_path} (branch={branch})")
            try:
                _try_clone(branch)
            except GitCommandError as e_main:
                logger.warning(f"Clone failed for branch '{branch}': {e_main}")

                if os.path.exists(repo_path):
                    shutil.rmtree(repo_path)

                # Fallback to master
                try:
                    logger.info("Retrying clone with branch 'master'")
                    _try_clone("master")
                except GitCommandError as e_master:
                    logger.warning(f"Clone failed for branch 'master': {e_master}")

                    if os.path.exists(repo_path):
                        shutil.rmtree(repo_path)

                    # Final fallback: remote default branch
                    logger.info("Retrying clone without specifying a branch (use remote HEAD)")
                    _try_clone(None)

            self.cloned_repos[repo_url] = repo_path
            logger.info(f"Successfully cloned {repo_url}")
            return repo_path

        except GitCommandError as e:
            logger.error(f"Git clone failed: {e}")
            raise

    def cleanup(self, repo_url: Optional[str] = None):
        """
        Clean up cloned repositories
        
        Args:
            repo_url: Specific repo to clean up, or None to clean all
        """
        if repo_url:
            if repo_url in self.cloned_repos:
                repo_path = self.cloned_repos[repo_url]
                if os.path.exists(repo_path):
                    shutil.rmtree(repo_path)
                    del self.cloned_repos[repo_url]
                    logger.info(f"Cleaned up {repo_url}")
        else:
            for repo_url, repo_path in list(self.cloned_repos.items()):
                if os.path.exists(repo_path):
                    shutil.rmtree(repo_path)
            self.cloned_repos.clear()
            logger.info("Cleaned up all repositories")

    def get_repository_path(self, repo_url: str) -> Optional[str]:
        """Get the local path of a cloned repository"""
        return self.cloned_repos.get(repo_url)
