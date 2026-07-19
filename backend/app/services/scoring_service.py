from __future__ import annotations


class ScoringService:
    def score_opportunity(self, evidence_count: int, problem_strength: int, risk_penalty: int) -> dict[str, float]:
        return {
            "user_problem_strength": float(problem_strength),
            "evidence_strength": min(5.0, evidence_count / 2),
            "differentiation_potential": max(1.0, 5.0 - risk_penalty / 2),
            "risk_penalty": float(risk_penalty),
            "total": float(problem_strength + min(5.0, evidence_count / 2) - risk_penalty),
        }

    def score_concept(self, user_acceptance: float, red_team_penalty: float, feasibility_score: float) -> float:
        return round(user_acceptance * 0.45 + feasibility_score * 0.4 - red_team_penalty * 0.15, 2)

