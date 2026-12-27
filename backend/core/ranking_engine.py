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