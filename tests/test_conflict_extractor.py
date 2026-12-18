import pytest
from git import Repo
from git.exc import GitCommandError

from backend.core.conflict_extractor import ConflictExtractor


@pytest.fixture
def demo_repo(tmp_path):
    repo = Repo.init(tmp_path, initial_branch="main")

    with repo.config_writer() as config:
        config.set_value("user", "name", "Test User")
        config.set_value("user", "email", "test@example.com")

    file = tmp_path / "calculator.py"
    file.write_text("def calculate(x): return x * 2\n")

    repo.index.add(["calculator.py"])
    repo.index.commit("Initial commit")

    return repo


def test_no_conflicts(demo_repo):
    extractor = ConflictExtractor(demo_repo.working_tree_dir)

    assert extractor.extract_conflicts() == []


def test_extract_conflict(demo_repo):
    repo = demo_repo
    file = repo.working_tree_dir + "/calculator.py"

    repo.git.checkout("-b", "feature")

    with open(file, "w") as f:
        f.write("def calculate(x): return x + 10\n")

    repo.index.add(["calculator.py"])
    repo.index.commit("Feature change")

    repo.git.checkout("main")

    with open(file, "w") as f:
        f.write("def calculate(x): return x * 3\n")

    repo.index.add(["calculator.py"])
    repo.index.commit("Main change")

    with pytest.raises(GitCommandError):
        repo.git.merge("feature")

    extractor = ConflictExtractor(repo.working_tree_dir)
    conflicts = extractor.extract_conflicts()

    assert len(conflicts) == 1
    assert conflicts[0]["file_path"] == "calculator.py"
    assert conflicts[0]["base"] == "def calculate(x): return x * 2\n"
    assert conflicts[0]["ours"] == "def calculate(x): return x * 3\n"
    assert conflicts[0]["theirs"] == "def calculate(x): return x + 10\n"