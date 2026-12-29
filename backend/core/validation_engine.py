from backend.core.repository_snapshot import RepositorySnapshot
from backend.services.docker_service import DockerService


class ValidationEngine:

    def __init__(self, docker_service=None):

        self.docker = docker_service or DockerService()
        self.snapshot = RepositorySnapshot()

    def validate(self, repo_path, conflict, candidate):

        if not candidate.get("evaluation", {}).get("eligible"):
            return {
                "status": "skipped",
                "reason": "Candidate is not eligible"
            }

        if not self.docker.is_available():
            return {
                "status": "unavailable",
                "reason": "Docker is not available"
            }

        with self.snapshot.create(
            repo_path,
            conflict["file_path"],
            candidate["code"]
        ) as directory:

            result = self.docker.run(
                directory,
                [
                    "python",
                    "-m",
                    "unittest",
                    "discover",
                    "-v"
                ],
                timeout=30
            )

        if result["status"] != "completed":
            return result

        if result["exit_code"] != 0:
            result["status"] = "failed"

        elif "Ran 0 tests" in result["stderr"]:
            result["status"] = "no_tests"

        elif "Ran " in result["stderr"]:
            result["status"] = "passed"

        else:
            result["status"] = "unknown"

        return result