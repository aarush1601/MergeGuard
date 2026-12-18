from git import Repo
from git.exc import GitCommandError

from backend.core.conflict_detector import ConflictDetector


def create_repo(tmp_path):
    repo = Repo.init(tmp_path, initial_branch="main")

    with repo.config_writer() as config:
        config.set_value("user", "name", "Test User")
        config.set_value("user", "email", "test@example.com")

    file = tmp_path / "calculator.py"
    file.write_text("def calculate(x): return x * 2\n")

    repo.index.add(["calculator.py"])
    repo.index.commit("Initial commit")

    return repo


def test_no_conflicts(tmp_path):
    create_repo(tmp_path)

    detector = ConflictDetector(tmp_path)

    assert detector.has_conflicts() is False
    assert detector.get_conflicted_files() == []


def test_merge_conflict(tmp_path):
    repo = create_repo(tmp_path)
    file = tmp_path / "calculator.py"

    repo.git.checkout("-b", "feature")

    file.write_text("def calculate(x): return x + 10\n")
    repo.index.add(["calculator.py"])
    repo.index.commit("Feature change")

    repo.git.checkout("main")

    file.write_text("def calculate(x): return x * 3\n")
    repo.index.add(["calculator.py"])
    repo.index.commit("Main change")

    try:
        repo.git.merge("feature")
    except GitCommandError:
        pass

    detector = ConflictDetector(tmp_path)

    assert detector.has_conflicts() is True
    assert detector.get_conflicted_files() == ["calculator.py"]
    assert detector.get_status()["conflict_count"] == 1


def test_status_output(tmp_path):
    create_repo(tmp_path)

    detector = ConflictDetector(tmp_path)

    assert detector.get_status() == {
        "has_conflicts": False,
        "conflict_count": 0,
        "conflicted_files": []
    }