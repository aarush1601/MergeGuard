import pytest

from backend.core.backup_manager import BackupManager


def test_create_backup(tmp_path):

    target = tmp_path / "calculator.py"
    target.write_text("original code")

    manager = BackupManager(tmp_path)
    backup = manager.create_backup("calculator.py")

    assert backup["file_path"] == "calculator.py"
    assert len(backup["backup_id"]) == 32


def test_restore_backup_content(tmp_path):

    target = tmp_path / "calculator.py"
    target.write_text("original code")

    manager = BackupManager(tmp_path)
    backup = manager.create_backup("calculator.py")

    target.write_text("modified code")

    metadata, content = manager.get_backup(
        backup["backup_id"]
    )

    assert content == b"original code"


def test_invalid_file_path(tmp_path):

    manager = BackupManager(tmp_path)

    with pytest.raises(ValueError):
        manager.get_file_path("../outside.py")


def test_missing_file(tmp_path):

    manager = BackupManager(tmp_path)

    with pytest.raises(FileNotFoundError):
        manager.create_backup("missing.py")


def test_invalid_backup_id(tmp_path):

    manager = BackupManager(tmp_path)

    with pytest.raises(ValueError):
        manager.get_backup("../invalid")


def test_corrupted_backup(tmp_path):

    target = tmp_path / "calculator.py"
    target.write_text("original code")

    manager = BackupManager(tmp_path)
    backup = manager.create_backup("calculator.py")

    backup_file = (
        manager.backup_dir
        / backup["backup_id"]
        / "original"
    )

    backup_file.write_text("corrupted content")

    with pytest.raises(ValueError):
        manager.get_backup(backup["backup_id"])