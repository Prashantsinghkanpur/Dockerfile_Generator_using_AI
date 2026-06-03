import docker
import logging
from typing import Tuple, Optional
from docker.errors import DockerException, BuildError

logger = logging.getLogger(__name__)


class DockerHandler:
    """Handles Docker build and run operations"""

    def __init__(self):
        self.client = None
        try:
            self.client = docker.from_env()
            self.client.ping()
        except DockerException as e:
            logger.warning(f"Docker unavailable at startup: {e}")

    def build_image(self, dockerfile_path: str, tag: str = "dockerforge:test") -> Tuple[bool, str, Optional[str]]:
        """
        Build Docker image from Dockerfile
        
        Args:
            dockerfile_path: Path to directory containing Dockerfile
            tag: Image tag
            
        Returns:
            Tuple of (success, output, error)
        """
        if not self.client:
            logger.warning("Docker is unavailable; skipping image build")
            return False, "", "Docker is not available on this machine"

        try:
            logger.info(f"Building image {tag} from {dockerfile_path}")
            
            # Build image
            image, build_logs = self.client.images.build(
                path=dockerfile_path,
                tag=tag,
                rm=True
            )
            
            # Collect build output
            output = ""
            for log in build_logs:
                if 'stream' in log:
                    output += log['stream']
                elif 'error' in log:
                    output += log['error']
            
            logger.info(f"Successfully built image {tag}")
            return True, output, None

        except BuildError as e:
            error_msg = str(e)
            logger.error(f"Build failed: {error_msg}")
            # Extract build logs
            build_output = ""
            if hasattr(e, 'build_log'):
                for log in e.build_log:
                    if 'stream' in log:
                        build_output += log['stream']
                    elif 'error' in log:
                        build_output += log['error']
            return False, build_output, error_msg

        except Exception as e:
            logger.error(f"Unexpected error during build: {e}")
            return False, "", str(e)

    def run_container(self, tag: str, timeout: int = 10) -> Tuple[bool, str, Optional[str]]:
        """
        Run container and capture output
        
        Args:
            tag: Image tag
            timeout: Container timeout in seconds
            
        Returns:
            Tuple of (success, output, error)
        """
        if not self.client:
            logger.warning("Docker is unavailable; skipping container run")
            return False, "", "Docker is not available on this machine"

        container = None
        try:
            logger.info(f"Running container from image {tag}")
            
            # Run container (detach so we can wait and inspect exit code)
            container = self.client.containers.run(
                tag,
                detach=True,
                remove=False
            )

            # Wait for completion / timeout
            try:
                exit_status = container.wait(timeout=timeout)
                status_code = exit_status.get("StatusCode", 1) if isinstance(exit_status, dict) else 1
            except docker.errors.APIError as e:
                raise e
            except Exception as e:
                # Timeout or other wait error
                raise RuntimeError(f"Container did not finish within {timeout}s: {e}")

            # Collect logs
            logs = container.logs().decode('utf-8', errors='replace')

            if int(status_code) == 0:
                logger.info(f"Container {container.id} verified successfully (exit 0)")
                return True, logs, None

            logger.error(f"Container {container.id} exited with non-zero code: {status_code}")
            return False, logs, f"Container exited with code {status_code}"

        except docker.errors.ContainerError as e:
            error_msg = str(e)
            logger.error(f"Container exited with error: {error_msg}")
            output = e.stderr.decode('utf-8') if e.stderr else ""
            return False, output, error_msg

        except Exception as e:
            logger.error(f"Error running container: {e}")
            return False, "", str(e)

        finally:
            # Cleanup container
            if container:
                try:
                    container.stop(timeout=5)
                    container.remove()
                except:
                    pass

    def cleanup_image(self, tag: str):
        """Remove image"""
        if not self.client:
            return

        try:
            self.client.images.remove(tag, force=True)
            logger.info(f"Removed image {tag}")
        except docker.errors.ImageNotFound:
            logger.warning(f"Image {tag} not found")
        except Exception as e:
            logger.error(f"Error removing image: {e}")

    def check_docker_daemon(self) -> bool:
        """Check if Docker daemon is running"""
        if not self.client:
            return False

        try:
            self.client.ping()
            return True
        except Exception:
            return False
