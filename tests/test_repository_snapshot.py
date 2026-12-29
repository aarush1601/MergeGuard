import pytest

from backend.core.repository_snapshot import RepositorySnapshot


def test_candidate_replacement(tmp_path):

    original = tmp_path / "calculator.py"
    original.write_text("x = 1")

    manager = RepositorySnapshot()

    with manager.create(
        tmp_path, "calculator.py", "x = 2"
    ) as snapshot:

        assert (snapshot / "calculator.py").read_text() == "x = 2"
        assert original.read_text() == "x = 1"


def test_snapshot_cleanup(tmp_path):

    manager = RepositorySnapshot()

    with manager.create(
        tmp_path, "calculator.py", "x = 2"
    ) as snapshot:

        assert snapshot.exists()

    assert not snapshot.exists()


def test_hidden_files_excluded(tmp_path):

    (tmp_path / ".env").write_text("SECRET=test")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "secret.py").write_text("x = 1")

    manager = RepositorySnapshot()

    with manager.create(
        tmp_path, "calculator.py", "x = 2"
    ) as snapshot:

        assert not (snapshot / ".env").exists()
        assert not (snapshot / ".git").exists()


def test_other_python_files_copied(tmp_path):

    (tmp_path / "helper.py").write_text("x = 10")

    manager = RepositorySnapshot()

    with manager.create(
        tmp_path, "calculator.py", "x = 2"
    ) as snapshot:

        assert (snapshot / "helper.py").exists()


def test_invalid_path(tmp_path):

    manager = RepositorySnapshot()

    with pytest.raises(ValueError):

        with manager.create(
            tmp_path, "../outside.py", "x = 2"
        ):
            pass


def test_non_python_file(tmp_path):

    manager = RepositorySnapshot()

    with pytest.raises(ValueError):

        with manager.create(
            tmp_path, "file.txt", "hello"
        ):
            pass