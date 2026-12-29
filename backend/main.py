import argparse
import json

from backend.core.conflict_detector import ConflictDetector
from backend.core.conflict_extractor import ConflictExtractor
from backend.core.ast_analyzer import ASTAnalyzer
from backend.core.resolution_engine import ResolutionEngine
from backend.core.ranking_engine import RankingEngine
from backend.core.validation_engine import ValidationEngine
from backend.services.gemini_service import GeminiService


def main():

    parser = argparse.ArgumentParser(
        description="MergeGuard conflict analysis tool"
    )

    parser.add_argument("repo_path")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--analyze", action="store_true")
    parser.add_argument("--resolve", action="store_true")
    parser.add_argument("--approve-ai", action="store_true")
    parser.add_argument("--validate", action="store_true")

    args = parser.parse_args()

    if args.resolve and not args.approve_ai:
        parser.error("--resolve requires --approve-ai")

    if args.validate and not args.resolve:
        parser.error("--validate requires --resolve")

    detector = ConflictDetector(args.repo_path)
    result = detector.get_status()

    if args.details or args.analyze or args.resolve:

        extractor = ConflictExtractor(args.repo_path)
        conflicts = extractor.extract_conflicts()

        python_conflicts = [
            conflict for conflict in conflicts
            if conflict["file_path"].endswith(".py")
        ]

        if args.details:
            result["conflicts"] = conflicts

        if args.analyze:
            analyzer = ASTAnalyzer()

            result["analysis"] = [
                analyzer.analyze_conflict(conflict)
                for conflict in python_conflicts
            ]

        if args.resolve:

            result["resolutions"] = []

            if python_conflicts:

                service = GeminiService()
                engine = ResolutionEngine(service)
                ranker = RankingEngine()

                validator = (
                    ValidationEngine() if args.validate else None
                )

                for conflict in python_conflicts:

                    try:
                        candidates = engine.generate_candidates(
                            conflict,
                            approved=args.approve_ai
                        )

                        ranked_candidates = ranker.rank(
                            conflict, candidates
                        )

                        if validator:

                            for candidate in ranked_candidates:

                                candidate["validation"] = validator.validate(
                                    args.repo_path,
                                    conflict,
                                    candidate
                                )

                            ranked_candidates = ranker.rank_validated(
                                ranked_candidates
                            )

                        result["resolutions"].append({
                            "file_path": conflict["file_path"],
                            "candidates": ranked_candidates
                        })

                    except Exception as error:

                        result["resolutions"].append({
                            "file_path": conflict["file_path"],
                            "error": str(error)
                        })

    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()