from git import Repo


class ConflictExtractor:

    def __init__(self, repo_path):
        self.repo = Repo(repo_path)

    def extract_conflicts(self):
        conflicts = self.repo.index.unmerged_blobs()
        results = []

        for file_path, entries in sorted(conflicts.items()):
            versions = {
                "base": None,
                "ours": None,
                "theirs": None
            }

            for stage, blob in entries:
                content = blob.data_stream.read().decode(
                    "utf-8", errors="replace"
                )

                if stage == 1:
                    versions["base"] = content
                elif stage == 2:
                    versions["ours"] = content
                elif stage == 3:
                    versions["theirs"] = content

            results.append({
                "file_path": file_path,
                **versions
            })

        return results