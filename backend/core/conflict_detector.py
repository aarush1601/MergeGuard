from git import Repo


class ConflictDetector:

    def __init__(self, repo_path):
        self.repo = Repo(repo_path)

    def get_conflicted_files(self):
        conflicts = self.repo.index.unmerged_blobs()
        return sorted(conflicts.keys())

    def has_conflicts(self):
        return len(self.get_conflicted_files()) > 0

    def get_status(self):
        files = self.get_conflicted_files()

        return {
            "has_conflicts": len(files) > 0,
            "conflict_count": len(files),
            "conflicted_files": files
        }