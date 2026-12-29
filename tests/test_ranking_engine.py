import pytest

from backend.core.ranking_engine import RankingEngine


@pytest.fixture
def conflict():
    return {
        "file_path": "calculator.py",
        "base": "def calculate(x): return x * 2",
        "ours": "def calculate(x): return x * 3",
        "theirs": "def calculate(x): return x + 10"
    }


def test_sorting(conflict):
    engine = RankingEngine()

    candidates = [
        {"code": "def calculate(x): return x * 3 + 10"},
        {"code": conflict["ours"]}
    ]

    results = engine.rank(conflict, candidates)

    assert results[0]["evaluation"]["score"] == 75
    assert results[1]["evaluation"]["score"] == 50


def test_equal_ranks(conflict):
    engine = RankingEngine()

    candidates = [
        {"code": conflict["ours"]},
        {"code": conflict["theirs"]}
    ]

    results = engine.rank(conflict, candidates)

    assert results[0]["rank"] == 1
    assert results[1]["rank"] == 1


def test_invalid_candidate_last(conflict):
    engine = RankingEngine()

    candidates = [
        {"code": "def calculate("},
        {"code": conflict["ours"]}
    ]

    results = engine.rank(conflict, candidates)

    assert results[0]["rank"] == 1
    assert results[1]["rank"] is None


def test_empty_candidates(conflict):
    engine = RankingEngine()

    assert engine.rank(conflict, []) == []


def test_original_candidate_preserved(conflict):
    engine = RankingEngine()

    candidate = {
        "name": "Favor OURS",
        "code": conflict["ours"],
        "explanation": "Preserves current branch",
        "risks": ["Discards incoming changes"]
    }

    results = engine.rank(conflict, [candidate])

    for key in candidate:
        assert results[0][key] == candidate[key]

    assert "evaluation" not in candidate


def test_independent_changes():
    engine = RankingEngine()

    conflict = {
        "file_path": "example.py",
        "base": "def a(): return 1\ndef b(): return 1",
        "ours": "def a(): return 2\ndef b(): return 1",
        "theirs": "def a(): return 1\ndef b(): return 2"
    }

    candidates = [
        {"code": conflict["ours"]},
        {"code": conflict["theirs"]},
        {"code": "def a(): return 2\ndef b(): return 2"}
    ]

    results = engine.rank(conflict, candidates)

    assert results[0]["evaluation"]["score"] == 100
    assert results[0]["rank"] == 1
    assert results[1]["rank"] == 2
    assert results[2]["rank"] == 2

def test_passed_candidate_ranked_first():

    candidates = [
        {
            "name": "A",
            "evaluation": {"eligible": True, "score": 100},
            "validation": {"status": "failed"}
        },
        {
            "name": "B",
            "evaluation": {"eligible": True, "score": 75},
            "validation": {"status": "passed"}
        }
    ]

    results = RankingEngine().rank_validated(candidates)

    assert results[0]["name"] == "B"
    assert results[0]["validation_rank"] == 1


def test_unverified_ranked_above_failed():

    candidates = [
        {
            "name": "A",
            "evaluation": {"eligible": True, "score": 100},
            "validation": {"status": "failed"}
        },
        {
            "name": "B",
            "evaluation": {"eligible": True, "score": 50},
            "validation": {"status": "unavailable"}
        }
    ]

    results = RankingEngine().rank_validated(candidates)

    assert results[0]["name"] == "B"


def test_validation_rank_tie():

    candidates = [
        {
            "name": name,
            "evaluation": {"eligible": True, "score": 75},
            "validation": {"status": "passed"}
        }
        for name in ["A", "B"]
    ]

    results = RankingEngine().rank_validated(candidates)

    assert results[0]["validation_rank"] == 1
    assert results[1]["validation_rank"] == 1


def test_ineligible_validation_rank():

    candidates = [
        {
            "name": "Invalid",
            "evaluation": {"eligible": False, "score": 0},
            "validation": {"status": "skipped"}
        }
    ]

    results = RankingEngine().rank_validated(candidates)

    assert results[0]["validation_rank"] is None