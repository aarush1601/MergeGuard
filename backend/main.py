import argparse
import json

from backend.core.conflict_detector import ConflictDetector


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repo_path")
    args = parser.parse_args()

    detector = ConflictDetector(args.repo_path)

    print(json.dumps(detector.get_status(), indent=4))


if __name__ == "__main__":
    main()