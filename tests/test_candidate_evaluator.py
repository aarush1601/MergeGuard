import pytest

from backend.core.candidate_evaluator import CandidateEvaluator


@pytest.fixture
def evaluator():
    return CandidateEvaluator()


@pytest.fixture
def conflict():
    return {
        "file_path": "calculator.py",
        "base": "def calculate(x): return x * 2",
        "ours": "def calculate(x): return x * 3",
        "theirs": "def calculate(x): return x + 10"
    }


def test_valid_syntax(evaluator):
    assert evaluator.check_syntax("x = 10")


def test_invalid_syntax(evaluator):
    assert not evaluator.check_syntax("def calculate(")


def test_formatting_ignored(evaluator):
    code1 = "def add(a, b): return a + b"
    code2 = "def add(a, b):\n    return a + b"

    assert evaluator.get_functions(code1) == \
        evaluator.get_functions(code2)


def test_added_function(evaluator):
    changes = evaluator.get_changed_functions(
        "x = 1",
        "def calculate(x): return x"
    )

    assert "calculate" in changes


def test_removed_function(evaluator):
    changes = evaluator.get_changed_functions(
        "def calculate(x): return x",
        "x = 1"
    )

    assert changes["calculate"] is None


def test_modified_function(evaluator, conflict):
    changes = evaluator.get_changed_functions(
        conflict["base"],
        conflict["ours"]
    )

    assert "calculate" in changes


def test_ours_preservation(evaluator, conflict):
    candidate = {"code": conflict["ours"]}

    result = evaluator.evaluate(conflict, candidate)

    assert result["score"] == 75
    assert result["ours_preservation"] == 100
    assert result["theirs_preservation"] == 0


def test_invalid_candidate(evaluator, conflict):
    candidate = {"code": "def calculate("}

    result = evaluator.evaluate(conflict, candidate)

    assert result["score"] == 0
    assert result["eligible"] is False


def test_unnecessary_changes(evaluator, conflict):
    code = conflict["ours"] + "\n\ndef extra(): pass"

    result = evaluator.evaluate(
        conflict, {"code": code}
    )

    assert result["unnecessary_changes"] == ["extra"]
    assert result["score"] == 70


def test_overlapping_changes(evaluator, conflict):
    result = evaluator.evaluate(
        conflict, {"code": conflict["ours"]}
    )

    assert result["overlapping_changes"] == ["calculate"]
    assert result["requires_manual_review"] is True


def test_missing_base(evaluator, conflict):
    conflict["base"] = None

    result = evaluator.evaluate(
        conflict, {"code": conflict["ours"]}
    )

    assert result["eligible"] is False
    assert result["score"] is None