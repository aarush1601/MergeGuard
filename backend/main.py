import argparse
import json
import sys

from backend.core.conflict_detector import ConflictDetector
from backend.core.conflict_extractor import ConflictExtractor
from backend.core.ast_analyzer import ASTAnalyzer
from backend.core.resolution_engine import ResolutionEngine
from backend.core.ranking_engine import RankingEngine
from backend.core.validation_engine import ValidationEngine
from backend.core.interactive_resolver import InteractiveResolver
from backend.core.resolution_manager import ResolutionManager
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
    parser.add_argument("--interactive", action="store_true")

    parser.add_argument(
        "--history",
        action="store_true",
        help="Show previous resolutions"
    )

    parser.add_argument(
        "--rollback",
        metavar="RESOLUTION_ID",
        help="Roll back a previous resolution"
    )

    args = parser.parse_args()

    # Validate arguments

    if args.resolve and not args.approve_ai:
        parser.error("--resolve requires --approve-ai")

    if args.validate and not args.resolve:
        parser.error("--validate requires --resolve")

    if args.interactive and not args.resolve:
        parser.error("--interactive requires --resolve")

    # History and rollback commands

    if args.history or args.rollback:

        if args.history and args.rollback:
            parser.error(
                "Use either --history or --rollback"
            )

        if (
            args.resolve or args.details or args.analyze
            or args.validate or args.interactive
            or args.approve_ai
        ):
            parser.error(
                "History and rollback are separate commands"
            )

        try:

            manager = ResolutionManager(args.repo_path)

            if args.history:

                records = manager.store.list_resolutions()
                history = []

                for record in records:

                    history.append({
                        "resolution_id": record["backup_id"],
                        "file_path": record["file_path"],
                        "status": record["status"],
                        "staged": (
                            record["staged"]
                            and record["status"] == "applied"
                        )
                    })

                print(json.dumps(history, indent=4))
                return

            if args.rollback:

                resolution = manager.store.load(
                    args.rollback
                )

                print(
                    "File:", resolution["file_path"],
                    file=sys.stderr
                )

                print(
                    "Status:", resolution["status"],
                    file=sys.stderr
                )

                print(
                    "Staged:", resolution["staged"],
                    file=sys.stderr
                )

                print(
                    "Type ROLLBACK to confirm:",
                    file=sys.stderr
                )

                confirmation = input().strip()

                if confirmation != "ROLLBACK":
                    print("Rollback cancelled", file=sys.stderr)
                    return

                result = manager.rollback(
                    resolution,
                    approved=True
                )

                print(json.dumps(result, indent=4))
                return

        except Exception as error:

            parser.exit(
                1, f"Operation failed: {error}\n"
            )

    # Detect repository conflicts

    detector = ConflictDetector(args.repo_path)
    result = detector.get_status()

    if args.details or args.analyze or args.resolve:

        extractor = ConflictExtractor(args.repo_path)
        conflicts = extractor.extract_conflicts()

        python_conflicts = [
            conflict for conflict in conflicts
            if conflict["file_path"].endswith(".py")
        ]

        # Extract conflict details

        if args.details:
            result["conflicts"] = conflicts

        # AST analysis

        if args.analyze:

            analyzer = ASTAnalyzer()

            result["analysis"] = [
                analyzer.analyze_conflict(conflict)
                for conflict in python_conflicts
            ]

        # Generate AI resolutions

        if args.resolve:

            result["resolutions"] = []

            if python_conflicts:

                service = GeminiService()
                engine = ResolutionEngine(service)
                ranker = RankingEngine()

                validator = (
                    ValidationEngine()
                    if args.validate else None
                )

                interactive = (
                    InteractiveResolver(args.repo_path)
                    if args.interactive else None
                )

                for conflict in python_conflicts:

                    try:

                        checksum = None

                        if interactive:

                            checksum = interactive.manager.get_checksum(
                                conflict["file_path"]
                            )

                        candidates = engine.generate_candidates(
                            conflict,
                            approved=args.approve_ai
                        )

                        # Structural ranking

                        ranked_candidates = ranker.rank(
                            conflict,
                            candidates
                        )

                        # Docker validation

                        if validator:

                            for candidate in ranked_candidates:

                                candidate["validation"] = (
                                    validator.validate(
                                        args.repo_path,
                                        conflict,
                                        candidate
                                    )
                                )

                            ranked_candidates = (
                                ranker.rank_validated(
                                    ranked_candidates
                                )
                            )

                        resolution_result = {
                            "file_path": conflict["file_path"],
                            "candidates": ranked_candidates
                        }

                        # Interactive application and staging

                        if interactive:

                            resolution_result["application"] = (
                                interactive.select(
                                    conflict,
                                    ranked_candidates,
                                    checksum
                                )
                            )

                        result["resolutions"].append(
                            resolution_result
                        )

                    except Exception as error:

                        result["resolutions"].append({
                            "file_path": conflict["file_path"],
                            "error": str(error)
                        })

    # Report final repository status

    if args.interactive:

        final_detector = ConflictDetector(args.repo_path)

        result["final_status"] = final_detector.get_status()

    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()