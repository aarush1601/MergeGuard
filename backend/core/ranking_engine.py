from backend.core.candidate_evaluator import CandidateEvaluator


class RankingEngine:

    def __init__(self):
        self.evaluator = CandidateEvaluator()

    def rank(self, conflict, candidates):

        results = []

        for candidate in candidates:
            evaluation = self.evaluator.evaluate(
                conflict, candidate
            )

            results.append({
                **candidate,
                "evaluation": evaluation
            })

        results.sort(
            key=lambda item: (
                item["evaluation"]["eligible"],
                item["evaluation"]["score"]
                if item["evaluation"]["score"] is not None
                else -1
            ),
            reverse=True
        )

        previous_score = None
        previous_rank = None

        for position, result in enumerate(results, start=1):

            evaluation = result["evaluation"]

            if not evaluation["eligible"]:
                result["rank"] = None
                continue

            score = evaluation["score"]

            if score == previous_score:
                result["rank"] = previous_rank
            else:
                result["rank"] = position

            previous_score = score
            previous_rank = result["rank"]

        return results

    def rank_validated(self, candidates):

        priorities = {
            "passed": 3,
            "failed": 1
        }

        results = sorted(
            candidates,
            key=lambda candidate: (
                candidate["evaluation"]["eligible"],
                priorities.get(
                    candidate.get("validation", {}).get("status"),
                    2
                ),
                candidate["evaluation"]["score"] or 0
            ),
            reverse=True
        )

        previous_key = None
        previous_rank = None

        for position, candidate in enumerate(results, start=1):

            if not candidate["evaluation"]["eligible"]:
                candidate["validation_rank"] = None
                continue

            key = (
                priorities.get(
                    candidate.get("validation", {}).get("status"),
                    2
                ),
                candidate["evaluation"]["score"]
            )

            if key == previous_key:
                candidate["validation_rank"] = previous_rank
            else:
                candidate["validation_rank"] = position

            previous_key = key
            previous_rank = candidate["validation_rank"]

        return results