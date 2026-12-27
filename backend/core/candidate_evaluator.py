import ast

from backend.core.ast_analyzer import ASTAnalyzer


class CandidateEvaluator:

    def __init__(self):
        self.analyzer = ASTAnalyzer()

    def check_syntax(self, code):

        if not isinstance(code, str) or not code.strip():
            return False

        try:
            compile(code, "<candidate>", "exec")
            return True

        except (SyntaxError, ValueError):
            return False

    def get_functions(self, code):

        if not self.check_syntax(code):
            return {}

        tree = ast.parse(code)

        functions = {}

        for node in tree.body:

            if isinstance(node, (ast.FunctionDef,
                                 ast.AsyncFunctionDef)):

                functions[node.name] = ast.dump(
                    node,
                    include_attributes=False
                )

        return functions
    def get_changed_functions(self, base, modified):

        base_functions = self.get_functions(base)
        modified_functions = self.get_functions(modified)

        all_names = set(base_functions) | set(modified_functions)

        changes = {}

        for name in sorted(all_names):

            if base_functions.get(name) != modified_functions.get(name):
                changes[name] = modified_functions.get(name)

        return changes
    def calculate_preservation(self, changes, candidate_functions):

        if not changes:
            return 1.0

        preserved = 0

        for name, expected in changes.items():

            if candidate_functions.get(name) == expected:
                preserved += 1

        return preserved / len(changes)
    def find_unnecessary_changes(self, base, ours, theirs, candidate):

        ours_changes = self.get_changed_functions(base, ours)
        theirs_changes = self.get_changed_functions(base, theirs)

        candidate_changes = self.get_changed_functions(
            base, candidate
        )

        expected_changes = set(ours_changes) | set(theirs_changes)

        unnecessary = set(candidate_changes) - expected_changes

        return sorted(unnecessary)
    def evaluate(self, conflict, candidate):

        code = candidate.get("code")

        if not self.check_syntax(code):
            return {
                "score": 0,
                "valid_syntax": False,
                "eligible": False,
                "reason": "Invalid Python syntax"
            }

        base = conflict["base"]
        ours = conflict["ours"]
        theirs = conflict["theirs"]

        if not all(
            isinstance(source, str) and self.check_syntax(source)
            for source in (base, ours, theirs)
        ):
            return {
                "score": None,
                "valid_syntax": True,
                "eligible": False,
                "reason": "Unsupported or invalid source versions"
            }

        candidate_functions = self.get_functions(code)

        ours_changes = self.get_changed_functions(base, ours)
        theirs_changes = self.get_changed_functions(base, theirs)

        ours_preservation = self.calculate_preservation(
            ours_changes,
            candidate_functions
        )

        theirs_preservation = self.calculate_preservation(
            theirs_changes,
            candidate_functions
        )

        unnecessary = self.find_unnecessary_changes(
            base, ours, theirs, code
        )

        syntax_score = 30

        ours_score = ours_preservation * 25
        theirs_score = theirs_preservation * 25

        integrity_score = max(0, 20 - len(unnecessary) * 5)

        total_score = (
            syntax_score
            + ours_score
            + theirs_score
            + integrity_score
        )
        overlapping = self.find_overlapping_changes(
            base, ours, theirs
        )
        return {
            "score": round(total_score, 2),
            "valid_syntax": True,
            "eligible": True,
            "ours_preservation": round(ours_preservation * 100, 2),
            "theirs_preservation": round(theirs_preservation * 100, 2),
            "unnecessary_changes": unnecessary,
            "overlapping_changes": overlapping,
            "requires_manual_review": True,
            "breakdown": {
                "syntax": syntax_score,
                "ours": ours_score,
                "theirs": theirs_score,
                "integrity": integrity_score
            }
        }
    def find_overlapping_changes(self, base, ours, theirs):

        ours_changes = self.get_changed_functions(base, ours)
        theirs_changes = self.get_changed_functions(base, theirs)

        overlapping = []

        for name in ours_changes:

            if name in theirs_changes:

                if ours_changes[name] != theirs_changes[name]:
                    overlapping.append(name)

        return sorted(overlapping)