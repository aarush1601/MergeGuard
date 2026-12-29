from unittest.mock import Mock

from backend.core.validation_engine import ValidationEngine


def create_candidate(eligible=True):

    return {
        "code": "x = 2",
        "evaluation": {
            "eligible": eligible
        }
    }


def test_validation_passed(tmp_path):

    docker = Mock()
    docker.is_available.return_value = True

    docker.run.return_value = {
        "status": "completed",
        "exit_code": 0,
        "stdout": "",
        "stderr": "Ran 3 tests\nOK"
    }

    engine = ValidationEngine(docker)

    result = engine.validate(
        tmp_path,
        {"file_path": "calculator.py"},
        create_candidate()
    )

    assert result["status"] == "passed"


def test_validation_failed(tmp_path):

    docker = Mock()
    docker.is_available.return_value = True

    docker.run.return_value = {
        "status": "completed",
        "exit_code": 1,
        "stdout": "",
        "stderr": "FAILED"
    }

    engine = ValidationEngine(docker)

    result = engine.validate(
        tmp_path,
        {"file_path": "calculator.py"},
        create_candidate()
    )

    assert result["status"] == "failed"


def test_docker_unavailable(tmp_path):

    docker = Mock()
    docker.is_available.return_value = False

    engine = ValidationEngine(docker)

    result = engine.validate(
        tmp_path,
        {"file_path": "calculator.py"},
        create_candidate()
    )

    assert result["status"] == "unavailable"
    docker.run.assert_not_called()


def test_ineligible_candidate(tmp_path):

    docker = Mock()

    engine = ValidationEngine(docker)

    result = engine.validate(
        tmp_path,
        {"file_path": "calculator.py"},
        create_candidate(False)
    )

    assert result["status"] == "skipped"
    docker.run.assert_not_called()


def test_no_tests(tmp_path):

    docker = Mock()
    docker.is_available.return_value = True

    docker.run.return_value = {
        "status": "completed",
        "exit_code": 0,
        "stdout": "",
        "stderr": "Ran 0 tests\nOK"
    }

    engine = ValidationEngine(docker)

    result = engine.validate(
        tmp_path,
        {"file_path": "calculator.py"},
        create_candidate()
    )

    assert result["status"] == "no_tests"


def test_validation_timeout(tmp_path):

    docker = Mock()
    docker.is_available.return_value = True

    docker.run.return_value = {
        "status": "timeout",
        "exit_code": None,
        "stdout": "",
        "stderr": "Execution timed out"
    }

    engine = ValidationEngine(docker)

    result = engine.validate(
        tmp_path,
        {"file_path": "calculator.py"},
        create_candidate()
    )

    assert result["status"] == "timeout"