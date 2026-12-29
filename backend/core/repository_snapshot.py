import tempfile
import shutil

from pathlib import Path
from contextlib import contextmanager


class RepositorySnapshot:

    @contextmanager
    def create(self, repo_path, file_path, code):

        repo_path = Path(repo_path).resolve()

        if not repo_path.is_dir():
            raise ValueError("Repository does not exist")

        relative_path = Path(file_path)

        if relative_path.is_absolute() or ".." in relative_path.parts:
            raise ValueError("Invalid candidate file path")

        if relative_path.suffix != ".py":
            raise ValueError("Only Python files are supported")

        with tempfile.TemporaryDirectory() as directory:

            snapshot = Path(directory) / "repository"
            snapshot.mkdir()

            for source in repo_path.rglob("*.py"):

                relative = source.relative_to(repo_path)

                if any(part.startswith(".") for part in relative.parts):
                    continue

                if source.is_symlink():
                    continue

                if any(
                    parent.is_symlink()
                    for parent in source.parents
                    if parent != repo_path and repo_path in parent.parents
                ):
                    continue

                if not source.is_file():
                    continue

                destination = snapshot / relative

                destination.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                shutil.copyfile(source, destination)

            candidate_path = snapshot / relative_path

            candidate_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            candidate_path.write_text(code, encoding="utf-8")

            yield snapshot