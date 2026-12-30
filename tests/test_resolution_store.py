import pytest

from backend.core.resolution_store import ResolutionStore


def sample_resolution():

    return {
        "backup_id": "a" * 32,
        "file_path": "calculator.py",
        "status": "applied",
        "staged": False
    }


def test_save_and_load(tmp_path):

    store = ResolutionStore(tmp_path)
    resolution = sample_resolution()

    resolution_id = store.save(resolution)

    assert store.load(resolution_id) == resolution


def test_persistent_storage(tmp_path):

    store = ResolutionStore(tmp_path)
    resolution = sample_resolution()

    resolution_id = store.save(resolution)

    new_store = ResolutionStore(tmp_path)

    assert new_store.load(resolution_id) == resolution


def test_update_resolution(tmp_path):

    store = ResolutionStore(tmp_path)
    resolution = sample_resolution()

    store.save(resolution)

    resolution["status"] = "rolled_back"

    store.save(resolution)

    saved = store.load(resolution["backup_id"])

    assert saved["status"] == "rolled_back"


def test_list_resolutions(tmp_path):

    store = ResolutionStore(tmp_path)

    first = sample_resolution()
    second = sample_resolution()

    second["backup_id"] = "b" * 32

    store.save(first)
    store.save(second)

    assert len(store.list_resolutions()) == 2


def test_invalid_resolution_id(tmp_path):

    store = ResolutionStore(tmp_path)

    with pytest.raises(ValueError):
        store.load("../invalid")


def test_missing_resolution(tmp_path):

    store = ResolutionStore(tmp_path)

    with pytest.raises(FileNotFoundError):
        store.load("c" * 32)