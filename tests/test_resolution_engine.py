import json
import pytest

from unittest.mock import Mock
from backend.core.resolution_engine import ResolutionEngine


@pytest.fixture
def conflict():
    return {
        "file_path": "calculator.py",
        "base": "def calculate(x): return x * 2",
        "ours": "def calculate(x): return x * 3",
        "theirs": "def calculate(x): return x + 10"
    }


def test_permission_required(conflict):
    service = Mock()
    engine = ResolutionEngine(service)

    with pytest.raises(PermissionError):
        engine.generate_candidates(conflict)

    service.generate.assert_not_called()


def test_valid_candidate(conflict):
    service = Mock()

    service.generate.return_value = json.dumps({
        "candidates": [
            {
                "name": "Combined",
                "code": "def calculate(x): return x * 3 + 10",
                "explanation": "Combines both operations",
                "risks": []
            }
        ]
    })

    engine = ResolutionEngine(service)
    results = engine.generate_candidates(conflict, approved=True)

    assert len(results) == 1
    assert results[0]["valid_syntax"] is True
    assert results[0]["name"] == "Combined"


def test_invalid_syntax(conflict):
    service = Mock()

    service.generate.return_value = json.dumps({
        "candidates": [
            {
                "name": "Invalid",
                "code": "def calculate("
            }
        ]
    })

    engine = ResolutionEngine(service)
    results = engine.generate_candidates(conflict, approved=True)

    assert results[0]["valid_syntax"] is False
    assert results[0]["syntax_error"] is not None


def test_invalid_json(conflict):
    service = Mock()
    service.generate.return_value = "Invalid response"

    engine = ResolutionEngine(service)

    with pytest.raises(ValueError):
        engine.generate_candidates(conflict, approved=True)


def test_invalid_structure(conflict):
    service = Mock()
    service.generate.return_value = '{"message": "Hello"}'

    engine = ResolutionEngine(service)

    with pytest.raises(ValueError):
        engine.generate_candidates(conflict, approved=True)


def test_candidate_limit(conflict):
    service = Mock()

    service.generate.return_value = json.dumps({
        "candidates": [
            {
                "name": f"Candidate {i}",
                "code": f"x = {i}"
            }
            for i in range(5)
        ]
    })

    engine = ResolutionEngine(service)
    results = engine.generate_candidates(conflict, approved=True)

    assert len(results) == 3


def test_markdown_response(conflict):
    service = Mock()

    service.generate.return_value = (
        '```json\n'
        '{"candidates": [{"name": "Test", "code": "x = 1"}]}'
        '\n```'
    )

    engine = ResolutionEngine(service)
    results = engine.generate_candidates(conflict, approved=True)

    assert len(results) == 1
    assert results[0]["valid_syntax"] is True