import hashlib
import os
import tempfile
import subprocess
from git import Repo

from backend.core.backup_manager import BackupManager
from backend.core.conflict_extractor import ConflictExtractor
from backend.core.resolution_store import ResolutionStore

class ResolutionManager:

    def __init__(self, repo_path):

        self.repo = Repo(repo_path)
        self.repo_path = self.repo.working_tree_dir

        self.backups = BackupManager(self.repo_path)
        self.store = ResolutionStore(self.repo_path)
        
    def get_conflict(self, file_path):

        extractor = ConflictExtractor(self.repo_path)

        for conflict in extractor.extract_conflicts():

            if conflict["file_path"] == file_path:
                return conflict

        raise ValueError("File is no longer conflicted")

    def get_checksum(self, file_path):

        target = self.backups.get_file_path(file_path)

        return hashlib.sha256(
            target.read_bytes()
        ).hexdigest()

    def write_file(self, target, content):

        mode = target.stat().st_mode & 0o777

        with tempfile.NamedTemporaryFile(
            dir=target.parent,
            delete=False
        ) as temporary:

            temporary_path = temporary.name

            try:
                temporary.write(content)
                temporary.flush()

                os.chmod(temporary_path, mode)
                os.replace(temporary_path, target)

            finally:
                if os.path.exists(temporary_path):
                    os.unlink(temporary_path)

    def apply(
        self,
        conflict,
        candidate,
        expected_checksum,
        approved=False
    ):

        if not approved:
            raise PermissionError("Manual approval required")

        if not candidate.get("evaluation", {}).get("eligible"):
            raise ValueError("Candidate is not eligible")

        file_path = conflict["file_path"]

        target = self.backups.get_file_path(file_path)

        if target.suffix != ".py":
            raise ValueError("Only Python files are supported")

        code = candidate["code"]

        compile(code, file_path, "exec")

        current_conflict = self.get_conflict(file_path)

        if current_conflict != conflict:
            raise ValueError("Conflict has changed")

        if self.get_checksum(file_path) != expected_checksum:
            raise ValueError("Working file has changed")

        index_entries = self.get_index_entries(file_path)

        if not index_entries:
            raise ValueError("No unmerged index entries found")

        head = self.repo.git.rev_parse("HEAD")
        merge_head = self.repo.git.rev_parse("MERGE_HEAD")

        backup = self.backups.create_backup(file_path)

        if backup["sha256"] != expected_checksum:
            raise ValueError("Working file changed during backup")

        content = code.encode("utf-8")

        self.write_file(target, content)

        resolution = {
            "status": "applied",
            "file_path": file_path,
            "backup_id": backup["backup_id"],
            "applied_sha256": hashlib.sha256(
                content
            ).hexdigest(),
            "index_entries": index_entries,
            "staged": False,
            "head": self.repo.git.rev_parse("HEAD"),
            "head": head,
            "merge_head": merge_head
        }

        self.store.save(resolution)

        return resolution
    def get_index_entries(self, file_path):

        return self.repo.git.ls_files(
            "-u", "--", file_path
        )
    def rollback(self, resolution, approved=False):

        if not approved:
            raise PermissionError("Manual approval required")

        if resolution["status"] != "applied":
            raise ValueError("Resolution is not applied")
        self.verify_merge(resolution)
        metadata, content = self.backups.get_backup(
            resolution["backup_id"]
        )

        file_path = metadata["file_path"]

        if file_path != resolution["file_path"]:
            raise ValueError("Backup file mismatch")

        if self.get_checksum(file_path) != resolution["applied_sha256"]:
            raise ValueError("File has changed since resolution")

        target = self.backups.get_file_path(file_path)

        if resolution["staged"]:

            current_entry = self.repo.git.ls_files(
                "-s", "--", file_path
            )

            if current_entry != resolution["staged_entry"]:
                raise ValueError("Staged entry has changed")
            
            self.restore_index(
                file_path,
                resolution["index_entries"]
            )

        else:

            if self.get_index_entries(file_path) != resolution["index_entries"]:
                raise ValueError("Git index has changed")

        self.write_file(target, content)

        updated = {
            **resolution,
            "status": "rolled_back",
            "index_restored": resolution["staged"]
        }

        self.store.save(updated)

        return updated
    def stage(self, resolution, approved=False):

        if not approved:
            raise PermissionError("Staging requires approval")

        if resolution["status"] != "applied":
            raise ValueError("Resolution is not applied")
        self.verify_merge(resolution)
        if resolution["staged"]:
            raise ValueError("Resolution is already staged")

        file_path = resolution["file_path"]

        if self.get_checksum(file_path) != resolution["applied_sha256"]:
            raise ValueError("Resolved file has changed")

        if self.get_index_entries(file_path) != resolution["index_entries"]:
            raise ValueError("Git index has changed")

        self.repo.git.add("--", file_path)

        staged_entry = self.repo.git.ls_files(
            "-s", "--", file_path
        )

        updated = {
            **resolution,
            "staged": True,
            "staged_entry": staged_entry
        }

        self.store.save(updated)

        return updated
    def restore_index(self, file_path, index_entries):

        if not index_entries:
            raise ValueError("Missing original index entries")

        entries = index_entries.splitlines()

        for entry in entries:

            details, path = entry.split("\t", 1)
            mode, sha, stage = details.split()

            if path != file_path:
                raise ValueError("Index path mismatch")

            if stage not in ("1", "2", "3"):
                raise ValueError("Invalid index stage")

        sha_length = len(sha)

        remove_entry = (
            f"0 {'0' * sha_length}\t{file_path}\n"
        )

        index_data = (
            remove_entry + index_entries + "\n"
        )

        subprocess.run(
            ["git", "update-index", "--index-info"],
            cwd=self.repo_path,
            input=index_data,
            text=True,
            capture_output=True,
            check=True
        )
    
    def verify_merge(self, resolution):

        current_head = self.repo.git.rev_parse("HEAD")

        current_merge = self.repo.git.rev_parse(
            "MERGE_HEAD"
        )

        if current_head != resolution["head"]:
            raise ValueError("HEAD has changed")

        if current_merge != resolution["merge_head"]:
            raise ValueError("Merge identity has changed")