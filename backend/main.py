import argparse
import json

from backend.core.conflict_detector import ConflictDetector
from backend.core.conflict_extractor import ConflictExtractor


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

    args = parser.parse_args()

    detector = ConflictDetector(args.repo_path)
    result = detector.get_status()

    if args.details:
        extractor = ConflictExtractor(args.repo_path)
        result["conflicts"] = extractor.extract_conflicts()

    print(json.dumps(result, indent=4))


if __name__ == "__main__":
    main()