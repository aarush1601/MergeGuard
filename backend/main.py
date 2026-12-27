import argparse
import json

from backend.core.conflict_detector import ConflictDetector
from backend.core.conflict_extractor import ConflictExtractor
from backend.core.ast_analyzer import ASTAnalyzer
from backend.core.resolution_engine import ResolutionEngine
from backend.services.gemini_service import GeminiService
from backend.core.ranking_engine import RankingEngine

def main():
    parser = argparse.ArgumentParser(
        description="MergeGuard conflict analysis tool"
    )

    parser.add_argument("repo_path")

    parser.add_argument(
        "--details",
        action="store_true",
        help="Show conflicting code versions"
    )

    parser.add_argument(
        "--analyze",
        action="store_true",
        help="Perform structural analysis"
    )

    parser.add_argument(
        "--resolve",
        action="store_true",
        help="Generate AI resolution candidates"
    )

    parser.add_argument(
        "--approve-ai",
        action="store_true",
        help="Allow source code to be sent to Gemini"
    )

    args = parser.parse_args()

    if args.resolve and not args.approve_ai:
        parser.error("--resolve requires --approve-ai")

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
                for conflict in python_conflicts:
                    try:
                        candidates = engine.generate_candidates(
                            conflict,
                            approved=args.approve_ai
                        )

                        ranked_candidates = ranker.rank(
                                conflict, candidates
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