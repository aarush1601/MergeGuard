import json
import ast

from backend.core.prompt_builder import PromptBuilder
from backend.core.ast_analyzer import ASTAnalyzer


class ResolutionEngine:

    def __init__(self, service):
        self.service = service
        self.prompt_builder = PromptBuilder()
        self.analyzer = ASTAnalyzer()

    def generate_candidates(self, conflict, approved=False):

        if not approved:
            raise PermissionError(
                "Permission required to send source code to AI"
            )

        analysis = self.analyzer.analyze_conflict(conflict)

        prompt = self.prompt_builder.build(
            conflict,
            analysis
        )

        response = self.service.generate(prompt)

        response = response.strip()

        if response.startswith("```"):
            lines = response.splitlines()
            response = "\n".join(lines[1:-1])

        try:
            data = json.loads(response)

        except json.JSONDecodeError:
            raise ValueError("AI returned invalid JSON")

        if not isinstance(data, dict):
            raise ValueError("Invalid AI response structure")

        candidates = data.get("candidates")

        if not isinstance(candidates, list):
            raise ValueError("No valid candidate list returned")

        results = []

        for candidate in candidates[:3]:

            if not isinstance(candidate, dict):
                continue

            code = candidate.get("code")

            if not isinstance(code, str) or not code.strip():
                continue

            try:
                ast.parse(code)
                valid_syntax = True
                syntax_error = None

            except SyntaxError as error:
                valid_syntax = False
                syntax_error = str(error)

            results.append({
                "name": candidate.get("name", "Unnamed"),
                "code": code,
                "explanation": candidate.get("explanation", ""),
                "risks": candidate.get("risks", []),
                "valid_syntax": valid_syntax,
                "syntax_error": syntax_error
            })

        return results