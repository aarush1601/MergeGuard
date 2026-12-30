import json
import hashlib
import uuid

from pathlib import Path
from datetime import datetime, timezone


class BackupManager:

    def __init__(self, repo_path):

        self.repo_path = Path(repo_path).resolve()
        self.backup_dir = self.repo_path / ".mergeguard" / "backups"

    def get_file_path(self, file_path):

        relative = Path(file_path)

        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Invalid file path")

        if relative.parts and relative.parts[0] in (
            ".git", ".mergeguard"
        ):
            raise ValueError("Protected file path")

        target = self.repo_path / relative

        for path in [target, *target.parents]:

            if path == self.repo_path:
                break

            if path.is_symlink():
                raise ValueError("Symbolic links are not supported")

        target = target.resolve()

        if not target.is_relative_to(self.repo_path):
            raise ValueError("File is outside repository")

        return target

    def create_backup(self, file_path):

        target = self.get_file_path(file_path)

        if not target.is_file():
            raise FileNotFoundError(file_path)

        content = target.read_bytes()

        backup_id = uuid.uuid4().hex

        directory = self.backup_dir / backup_id

        directory.mkdir(
            parents=True,
            mode=0o700,
            exist_ok=False
        )

        metadata = {
            "backup_id": backup_id,
            "file_path": str(file_path),
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "sha256": hashlib.sha256(content).hexdigest()
        }

        (directory / "original").write_bytes(content)

        (directory / "metadata.json").write_text(
            json.dumps(metadata, indent=4),
            encoding="utf-8"
        )

        return metadata

    def get_backup(self, backup_id):

        if (
            len(backup_id) != 32
            or any(c not in "0123456789abcdef" for c in backup_id)
        ):
            raise ValueError("Invalid backup ID")

        directory = self.backup_dir / backup_id

        metadata = json.loads(
            (directory / "metadata.json").read_text(
                encoding="utf-8"
            )
        )

        content = (directory / "original").read_bytes()

        checksum = hashlib.sha256(content).hexdigest()

        if checksum != metadata["sha256"]:
            raise ValueError("Backup integrity check failed")

        return metadata, content