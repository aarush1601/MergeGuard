import ast


class ASTAnalyzer:

    def analyze(self, source):
        result = {
            "valid_syntax": True,
            "error": None,
            "functions": {},
            "classes": [],
            "imports": []
        }

        if source is None:
            result["valid_syntax"] = False
            result["error"] = "Source version unavailable"
            return result

        try:
            tree = ast.parse(source)

        except SyntaxError as error:
            result["valid_syntax"] = False
            result["error"] = str(error)
            return result

        for node in tree.body:

            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                result["functions"][node.name] = ast.dump(
                    node,
                    include_attributes=False
                )

            elif isinstance(node, ast.ClassDef):
                result["classes"].append(node.name)

            elif isinstance(node, ast.Import):
                for alias in node.names:
                    result["imports"].append(alias.name)

            elif isinstance(node, ast.ImportFrom):
                module = "." * node.level + (node.module or "")

                for alias in node.names:
                    result["imports"].append(
                        f"from {module} import {alias.name}"
                    )
        return result
    def compare(self, original, modified):
        before = self.analyze(original)
        after = self.analyze(modified)

        if not before["valid_syntax"] or not after["valid_syntax"]:
            return {
                "success": False,
                "original_error": before["error"],
                "modified_error": after["error"]
            }

        old_functions = before["functions"]
        new_functions = after["functions"]

        old_names = set(old_functions)
        new_names = set(new_functions)

        return {
            "success": True,

            "added_functions": sorted(new_names - old_names),

            "removed_functions": sorted(old_names - new_names),

            "modified_functions": sorted(
                name for name in old_names & new_names
                if old_functions[name] != new_functions[name]
            ),

            "added_classes": sorted(
                set(after["classes"]) - set(before["classes"])
            ),

            "removed_classes": sorted(
                set(before["classes"]) - set(after["classes"])
            ),

            "added_imports": sorted(
                set(after["imports"]) - set(before["imports"])
            ),

            "removed_imports": sorted(
                set(before["imports"]) - set(after["imports"])
            )
        }

    def analyze_conflict(self, conflict):
        base = conflict["base"]
        ours = conflict["ours"]
        theirs = conflict["theirs"]

        ours_changes = self.compare(base, ours)
        theirs_changes = self.compare(base, theirs)

        overlapping_functions = []

        if ours_changes["success"] and theirs_changes["success"]:
            ours_affected = set(
                ours_changes["added_functions"]
                + ours_changes["removed_functions"]
                + ours_changes["modified_functions"]
            )

            theirs_affected = set(
                theirs_changes["added_functions"]
                + theirs_changes["removed_functions"]
                + theirs_changes["modified_functions"]
            )

            overlapping_functions = sorted(
                ours_affected & theirs_affected
            )

        return {
            "file_path": conflict["file_path"],
            "ours_changes": ours_changes,
            "theirs_changes": theirs_changes,
            "overlapping_functions": overlapping_functions
        }