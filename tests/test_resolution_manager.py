import pytest

from git import Repo, GitCommandError

from backend.core.resolution_manager import ResolutionManager
from backend.core.ranking_engine import RankingEngine


@pytest.fixture
def conflicted_repo(tmp_path):

    repo = Repo.init(tmp_path)

    repo.git.config("user.name", "MergeGuard Test")
    repo.git.config("user.email", "test@example.com")
    repo.git.config("commit.gpgsign", "false")

    target = tmp_path / "calculator.py"

    target.write_text("def calculate(x): return x * 2\n")

    repo.index.add(["calculator.py"])
    repo.index.commit("Base version")

    original_branch = repo.active_branch.name

    repo.git.checkout("-b", "feature")

    target.write_text("def calculate(x): return x + 10\n")

    repo.index.add(["calculator.py"])
    repo.index.commit("Feature version")

    repo.git.checkout(original_branch)

    target.write_text("def calculate(x): return x * 3\n")

    repo.index.add(["calculator.py"])
    repo.index.commit("Main version")

    with pytest.raises(GitCommandError):
        repo.git.merge("feature")

    return tmp_path


def prepare_resolution(repo_path):

    manager = ResolutionManager(repo_path)

    conflict = manager.get_conflict("calculator.py")

    checksum = manager.get_checksum("calculator.py")

    candidate = RankingEngine().rank(
        conflict,
        [{
            "name": "OURS",
            "code": conflict["ours"]
        }]
    )[0]

    return manager, conflict, candidate, checksum


def test_apply_resolution(conflicted_repo):

    manager, conflict, candidate, checksum = (
        prepare_resolution(conflicted_repo)
    )

    result = manager.apply(
        conflict,
        candidate,
        checksum,
        approved=True
    )

    assert result["status"] == "applied"
    assert result["staged"] is False

    target = conflicted_repo / "calculator.py"

    assert target.read_text() == candidate["code"]


def test_requires_approval(conflicted_repo):

    manager, conflict, candidate, checksum = (
        prepare_resolution(conflicted_repo)
    )

    with pytest.raises(PermissionError):

        manager.apply(
            conflict,
            candidate,
            checksum
        )


def test_reject_changed_file(conflicted_repo):

    manager, conflict, candidate, checksum = (
        prepare_resolution(conflicted_repo)
    )

    target = conflicted_repo / "calculator.py"
    target.write_text("unexpected change")

    with pytest.raises(ValueError):

        manager.apply(
            conflict,
            candidate,
            checksum,
            approved=True
        )


def test_stage_resolution(conflicted_repo):

    manager, conflict, candidate, checksum = (
        prepare_resolution(conflicted_repo)
    )

    result = manager.apply(
        conflict,
        candidate,
        checksum,
        approved=True
    )

    result = manager.stage(result, approved=True)

    assert result["staged"] is True
    assert manager.get_index_entries("calculator.py") == ""


def test_unstaged_rollback(conflicted_repo):

    manager, conflict, candidate, checksum = (
        prepare_resolution(conflicted_repo)
    )

    result = manager.apply(
        conflict,
        candidate,
        checksum,
        approved=True
    )

    result = manager.rollback(result, approved=True)

    assert result["status"] == "rolled_back"

    assert manager.get_checksum("calculator.py") == checksum


def test_staged_rollback(conflicted_repo):

    manager, conflict, candidate, checksum = (
        prepare_resolution(conflicted_repo)
    )

    original_index = manager.get_index_entries(
        "calculator.py"
    )

    result = manager.apply(
        conflict,
        candidate,
        checksum,
        approved=True
    )

    result = manager.stage(result, approved=True)

    result = manager.rollback(result, approved=True)

    assert result["status"] == "rolled_back"
    assert result["index_restored"] is True

    assert manager.get_checksum("calculator.py") == checksum

    assert manager.get_index_entries(
        "calculator.py"
    ) == original_index


def test_persistent_rollback(conflicted_repo):

    manager, conflict, candidate, checksum = (
        prepare_resolution(conflicted_repo)
    )

    result = manager.apply(
        conflict,
        candidate,
        checksum,
        approved=True
    )

    result = manager.stage(result, approved=True)

    new_manager = ResolutionManager(conflicted_repo)

    saved = new_manager.store.load(result["backup_id"])

    result = new_manager.rollback(saved, approved=True)

    assert result["status"] == "rolled_back"

    assert new_manager.get_checksum(
        "calculator.py"
    ) == checksum