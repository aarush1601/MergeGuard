import subprocess
import uuid

from pathlib import Path


class DockerService:

    def __init__(self, image="python:3.14-slim"):
        self.image = image

    def is_available(self):

        try:
            result = subprocess.run(
                ["docker", "info"],
                capture_output=True,
                timeout=10
            )

            return result.returncode == 0

        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def run(self, directory, command, timeout=30):

        directory = str(Path(directory).resolve())
        container_name = f"mergeguard-{uuid.uuid4().hex}"

        docker_command = [
            "docker", "run",
            "--rm",
            "--name", container_name,
            "--pull", "never",
            "--network", "none",
            "--memory", "256m",
            "--memory-swap", "256m",
            "--cpus", "0.5",
            "--pids-limit", "64",
            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges:true",
            "--user", "65534:65534",
            "--read-only",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=32m",
            "--mount",
            f"type=bind,source={directory},target=/workspace,readonly",
            "--workdir", "/workspace",
            "--env", "PYTHONDONTWRITEBYTECODE=1",
            self.image,
            *command
        ]

        try:
            result = subprocess.run(
                docker_command,
                capture_output=True,
                text=True,
                timeout=timeout
            )

            return {
                "status": (
                    "completed"
                    if result.returncode not in (125, 126, 127)
                    else "error"
                ),
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }

        except subprocess.TimeoutExpired:

            return {
                "status": "timeout",
                "exit_code": None,
                "stdout": "",
                "stderr": "Execution timed out"
            }

        except OSError as error:

            return {
                "status": "error",
                "exit_code": None,
                "stdout": "",
                "stderr": str(error)
            }

        finally:
            try:
                subprocess.run(
                    ["docker", "rm", "-f", container_name],
                    capture_output=True,
                    timeout=10
                )
            except (OSError, subprocess.TimeoutExpired):
                pass