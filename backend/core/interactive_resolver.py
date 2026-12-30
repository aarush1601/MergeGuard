import sys

from backend.core.resolution_manager import ResolutionManager


class InteractiveResolver:

    def __init__(self, repo_path):
        self.manager = ResolutionManager(repo_path)

    def show(self, message):
        print(message, file=sys.stderr)

    def ask(self, message):
        self.show(message)
        return input().strip()

    def select(self, conflict, candidates, checksum):

        eligible = [
            candidate for candidate in candidates
            if candidate["evaluation"]["eligible"]
        ]

        if not eligible:
            self.show("No eligible candidates found")
            return None

        self.show(f"\nConflict: {conflict['file_path']}")

        for number, candidate in enumerate(eligible, start=1):

            score = candidate["evaluation"]["score"]

            validation = candidate.get(
                "validation", {}
            ).get("status", "not tested")

            self.show(
                f"{number}. {candidate['name']} "
                f"| Score: {score}/100 "
                f"| Validation: {validation}"
            )

        self.show("0. Skip this conflict")

        while True:

            choice = self.ask("\nSelect a candidate:")

            if choice == "0":
                return None

            if choice.isdigit():
                number = int(choice)

                if 1 <= number <= len(eligible):
                    break

            self.show("Invalid selection. Try again.")

        candidate = eligible[number - 1]

        self.show("\nSelected candidate:")
        self.show(candidate["name"])

        self.show("\nExplanation:")
        self.show(candidate.get("explanation", ""))

        self.show("\nRisks:")

        for risk in candidate.get("risks", []):
            self.show(f"- {risk}")

        self.show("\nProposed code:")
        self.show(candidate["code"])

        validation = candidate.get(
            "validation", {}
        ).get("status", "not tested")

        if validation != "passed":
            self.show(
                "\nWARNING: Candidate has not passed validation."
            )

        confirmation = self.ask(
            "\nType APPLY to confirm this resolution:"
        )

        if confirmation != "APPLY":
            self.show("Resolution cancelled")
            return None

        resolution = self.manager.apply(
            conflict,
            candidate,
            expected_checksum=checksum,
            approved=True
        )

        self.show("\nResolution applied successfully")
        self.show(f"Resolution ID: {resolution['backup_id']}")

        confirmation = self.ask(
            "\nType STAGE to stage the resolved file:"
        )

        if confirmation == "STAGE":

            resolution = self.manager.stage(
                resolution,
                approved=True
            )

            self.show("Resolution staged successfully")

        else:
            self.show("Resolution left unstaged")

        return resolution