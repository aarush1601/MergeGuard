import subprocess

from unittest.mock import patch
from backend.services.docker_service import DockerService


@patch("backend.services.docker_service.subprocess.run")
def test_docker_available(mock_run):

    mock_run.return_value.returncode = 0

    assert DockerService().is_available() is True


@patch("backend.services.docker_service.subprocess.run")
def test_docker_missing(mock_run):

    mock_run.side_effect = FileNotFoundError

    assert DockerService().is_available() is False


@patch("backend.services.docker_service.subprocess.run")
def test_successful_execution(mock_run, tmp_path):

    mock_run.return_value = subprocess.CompletedProcess(
        args=[],
        returncode=0,
        stdout="Hello",
        stderr=""
    )

    result = DockerService().run(
        tmp_path, ["python", "--version"]
    )

    assert result["status"] == "completed"
    assert result["exit_code"] == 0


@patch("backend.services.docker_service.subprocess.run")
def test_execution_timeout(mock_run, tmp_path):

    mock_run.side_effect = [
        subprocess.TimeoutExpired("docker", 5),
        subprocess.CompletedProcess([], 0)
    ]

    result = DockerService().run(
        tmp_path, ["python", "test.py"], timeout=5
    )

    assert result["status"] == "timeout"
    assert mock_run.call_count == 2


@patch("backend.services.docker_service.subprocess.run")
def test_security_restrictions(mock_run, tmp_path):

    mock_run.return_value = subprocess.CompletedProcess(
        [], 0, "", ""
    )

    DockerService().run(
        tmp_path, ["python", "--version"]
    )

    command = mock_run.call_args_list[0].args[0]

    assert "--network" in command
    assert command[command.index("--network") + 1] == "none"
    assert "--read-only" in command
    assert "--memory" in command
    assert "--pids-limit" in command
    assert "--cap-drop" in command
    assert "--user" in command
    assert "--security-opt" in command