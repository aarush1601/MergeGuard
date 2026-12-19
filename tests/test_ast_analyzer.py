from backend.core.ast_analyzer import ASTAnalyzer


def test_valid_syntax():
    analyzer = ASTAnalyzer()
    result = analyzer.analyze("def calculate(x): return x * 2")

    assert result["valid_syntax"] is True
    assert "calculate" in result["functions"]


def test_invalid_syntax():
    analyzer = ASTAnalyzer()
    result = analyzer.analyze("def calculate(")

    assert result["valid_syntax"] is False
    assert result["error"] is not None


def test_missing_source():
    analyzer = ASTAnalyzer()
    result = analyzer.analyze(None)

    assert result["valid_syntax"] is False


def test_modified_function():
    analyzer = ASTAnalyzer()

    result = analyzer.compare(
        "def calculate(x): return x * 2",
        "def calculate(x): return x * 3"
    )

    assert result["modified_functions"] == ["calculate"]


def test_added_function():
    analyzer = ASTAnalyzer()

    result = analyzer.compare(
        "",
        "def calculate(x): return x * 2"
    )

    assert result["added_functions"] == ["calculate"]


def test_removed_function():
    analyzer = ASTAnalyzer()

    result = analyzer.compare(
        "def calculate(x): return x * 2",
        ""
    )

    assert result["removed_functions"] == ["calculate"]


def test_formatting_changes():
    analyzer = ASTAnalyzer()

    result = analyzer.compare(
        "def calculate(x): return x * 2",
        "def calculate(x):\n    return x * 2"
    )

    assert result["modified_functions"] == []


def test_import_changes():
    analyzer = ASTAnalyzer()

    result = analyzer.compare(
        "import math",
        "import json"
    )

    assert result["added_imports"] == ["json"]
    assert result["removed_imports"] == ["math"]


def test_overlapping_functions():
    analyzer = ASTAnalyzer()

    conflict = {
        "file_path": "calculator.py",
        "base": "def calculate(x): return x * 2",
        "ours": "def calculate(x): return x * 3",
        "theirs": "def calculate(x): return x + 10"
    }

    result = analyzer.analyze_conflict(conflict)

    assert result["overlapping_functions"] == ["calculate"]