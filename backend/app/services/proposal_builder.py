from __future__ import annotations


class ProposalBuilderService:
    def build(
        self,
        project: dict,
        opportunities: list[dict],
        concepts: list[dict],
        evaluations: list[dict],
        final_concept: dict | None,
    ) -> dict:
        concept_map = {concept["id"]: concept for concept in concepts}
        final_evaluations = [item for item in evaluations if final_concept and item["concept_id"] == final_concept["id"]]
        return {
            "background": {
                "category": project["category"],
                "scenario": project["scenario"],
                "target_market": project["target_market"],
                "exploration_goal": project["exploration_goal"],
            },
            "target_users": project["target_users"],
            "opportunities": opportunities,
            "concepts": concepts,
            "final_concept": final_concept,
            "final_concept_evaluations": final_evaluations,
            "decision_path": {
                "selected_concept_id": final_concept["id"] if final_concept else None,
                "reason": "基于用户接受度、红队风险与可行性综合得分自动选择。",
            },
            "concept_evolution": [
                {
                    "concept_id": concept["id"],
                    "name": concept["name"],
                    "version": concept["version"],
                    "status": concept["status"],
                    "revision_reason": concept.get("revision_reason"),
                    "source_opportunity": concept_map.get(concept["id"], {}),
                }
                for concept in concepts
            ],
        }

