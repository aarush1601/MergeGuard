from backend.core.prompt_builder import PromptBuilder


def test_prompt_contains_conflict():
    builder = PromptBuilder()

    conflict = {
        "file_path": "calculator.py",
        "base": "return x * 2",
        "ours": "return x * 3",
        "theirs": "return x + 10"
    }

    analysis = {
        "overlapping_functions": ["calculate"]
    }

    prompt = builder.build(conflict, analysis)

    assert "calculator.py" in prompt
    assert "return x * 2" in prompt
    assert "return x * 3" in prompt
    assert "return x + 10" in prompt
    assert "calculate" in prompt


def test_prompt_requests_json():
    builder = PromptBuilder()

    conflict = {
        "file_path": "example.py",
        "base": "",
        "ours": "",
        "theirs": ""
    }

    prompt = builder.build(conflict, {})

    assert "valid JSON" in prompt
    assert "candidates" in prompt