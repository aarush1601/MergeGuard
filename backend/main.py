import argparse
import json

from backend.core.conflict_detector import ConflictDetector
from backend.core.conflict_extractor import ConflictExtractor
from backend.core.ast_analyzer import ASTAnalyzer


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
        help="Perform structural analysis of Python conflicts"
    )

    args = parser.parse_args()

    detector = ConflictDetector(args.repo_path)
    result = detector.get_status()

    if args.details or args.analyze:
        extractor = ConflictExtractor(args.repo_path)
        conflicts = extractor.extract_conflicts()

        if args.details:
            result["conflicts"] = conflicts

        if args.analyze:
            analyzer = ASTAnalyzer()

            result["analysis"] = [
                analyzer.analyze_conflict(conflict)
                for conflict in conflicts
                if conflict["file_path"].endswith(".py")
            ]

    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()