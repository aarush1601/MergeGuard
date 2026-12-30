import json
import os
import tempfile

from pathlib import Path


class ResolutionStore:

    def __init__(self, repo_path):

        self.directory = (
            Path(repo_path).resolve()
            / ".mergeguard"
            / "resolutions"
        )

        self.directory.mkdir(
            parents=True,
            mode=0o700,
            exist_ok=True
        )

    def get_path(self, resolution_id):

        if (
            len(resolution_id) != 32
            or any(
                c not in "0123456789abcdef"
                for c in resolution_id
            )
        ):
            raise ValueError("Invalid resolution ID")

        return self.directory / f"{resolution_id}.json"

    def save(self, resolution):

        resolution_id = resolution["backup_id"]

        path = self.get_path(resolution_id)

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=self.directory,
            delete=False
        ) as temporary:

            temporary_path = temporary.name

            try:
                json.dump(resolution, temporary, indent=4)
                temporary.flush()

                os.replace(temporary_path, path)

            finally:
                if os.path.exists(temporary_path):
                    os.unlink(temporary_path)

        return resolution_id

    def load(self, resolution_id):

        path = self.get_path(resolution_id)

        return json.loads(
            path.read_text(encoding="utf-8")
        )

    def list_resolutions(self):

        results = []

        for path in sorted(self.directory.glob("*.json")):

            results.append(self.load(path.stem))

        return results