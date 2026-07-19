from __future__ import annotations

from app.core.constants import WorkflowStatus
from app.dependencies import (
    concept_repository,
    evaluation_repository,
    opportunity_repository,
    project_repository,
    proposal_repository,
    workflow_event_service,
    workflow_repository,
)
from app.schemas.workflow import WorkflowEvent
from app.workflow.nodes.aggregate_evaluations import aggregate_evaluations
from app.workflow.nodes.assess_feasibility import assess_feasibility
from app.workflow.nodes.discover_opportunities import discover_opportunities
from app.workflow.nodes.extract_evidence import extract_evidence
from app.workflow.nodes.generate_concepts import generate_concepts
from app.workflow.nodes.generate_proposal import generate_proposal
from app.workflow.nodes.prepare_context import prepare_context
from app.workflow.nodes.rank_opportunities import rank_opportunities
from app.workflow.nodes.revise_concepts import revise_concepts
from app.workflow.nodes.run_red_team import run_red_team
from app.workflow.nodes.select_final_concept import select_final_concept
from app.workflow.nodes.simulate_users import simulate_users
from app.workflow.routers import route_after_evaluation
from app.workflow.state import ProductWorkflowState


class ProductWorkflow:
    async def run(self, project_id: str, run_id: str) -> None:
        state: ProductWorkflowState = {
            "project_id": project_id,
            "run_id": run_id,
            "current_round": 1,
            "errors": [],
        }
        workflow_repository.update(run_id, status=WorkflowStatus.RUNNING.value)
        project_repository.update(project_id, payload={"status": "running"})
        try:
            state = await self._step(
                state,
                "prepare_context",
                "任务上下文准备",
                5,
                prepare_context,
                "正在装载项目上下文和资料信息",
            )
            state = await self._step(
                state,
                "extract_evidence",
                "证据提取",
                15,
                extract_evidence,
                "正在读取已解析证据",
            )
            state = await self._step(
                state,
                "discover_opportunities",
                "产品机会发现",
                30,
                discover_opportunities,
                "正在从证据中发现产品机会",
            )
            state = await self._step(
                state,
                "rank_opportunities",
                "机会筛选",
                40,
                rank_opportunities,
                "正在自动筛选 Top 3 产品机会",
            )
            state = await self._step(
                state,
                "generate_concepts",
                "概念生成",
                50,
                generate_concepts,
                "正在生成差异化候选概念",
            )
            state = await self._evaluation_loop(state)
            state = await self._step(
                state,
                "generate_proposal",
                "提案生成",
                95,
                generate_proposal,
                "正在组织最终提案",
            )
            proposal_repository.upsert(
                project_id,
                state.get("final_concept", {}).get("id") if state.get("final_concept") else None,
                state.get("proposal", {}),
            )
            workflow_repository.update(
                run_id,
                current_step="completed",
                progress=100,
                status=WorkflowStatus.COMPLETED.value,
                summary="工作流已完成",
            )
            project_repository.update(project_id, payload={"status": "completed"})
            await workflow_event_service.publish(
                WorkflowEvent(
                    run_id=run_id,
                    step="completed",
                    step_name="工作流完成",
                    progress=100,
                    message="产品机会、概念挑战与提案生成均已完成",
                )
            )
        except Exception as exc:
            workflow_repository.update(run_id, status=WorkflowStatus.FAILED.value, error=str(exc))
            project_repository.update(project_id, payload={"status": "failed"})
            await workflow_event_service.publish(
                WorkflowEvent(
                    run_id=run_id,
                    step="failed",
                    step_name="执行失败",
                    progress=100,
                    message=str(exc),
                )
            )
            raise

    async def _evaluation_loop(self, state: ProductWorkflowState) -> ProductWorkflowState:
        state = await self._persist_concepts(state)
        state = await self._step(
            state,
            "simulate_users",
            "AI用户模拟",
            60,
            simulate_users,
            "正在比较4类用户在不同差旅场景下的反馈",
        )
        state = await self._persist_evaluations(state, "user_evaluations", "user")
        state = await self._step(
            state,
            "run_red_team",
            "红队挑战",
            70,
            run_red_team,
            "正在寻找需求、替代方案与极端场景风险",
        )
        state = await self._persist_evaluations(state, "red_team_evaluations", "red_team")
        state = await self._step(
            state,
            "assess_feasibility",
            "可行性评估",
            80,
            assess_feasibility,
            "正在评估技术、安全、体验与商业可行性",
        )
        state = await self._persist_evaluations(state, "feasibility_evaluations", "feasibility")
        state = await self._step(
            state,
            "aggregate_evaluations",
            "综合评价",
            85,
            aggregate_evaluations,
            "正在综合三类评价结果",
        )

        route = route_after_evaluation(state)
        if route == "revise":
            state = await self._step(
                state,
                "revise_concepts",
                "自动修订",
                90,
                revise_concepts,
                "正在基于评价结果生成下一轮概念版本",
            )
            state = await self._persist_concepts(state)
            state = await self._step(
                state,
                "simulate_users",
                "AI用户模拟",
                91,
                simulate_users,
                "正在重新验证修订后概念",
            )
            state = await self._persist_evaluations(state, "user_evaluations", "user")
            state = await self._step(
                state,
                "run_red_team",
                "红队挑战",
                92,
                run_red_team,
                "正在重新挑战修订后概念",
            )
            state = await self._persist_evaluations(state, "red_team_evaluations", "red_team")
            state = await self._step(
                state,
                "assess_feasibility",
                "可行性评估",
                93,
                assess_feasibility,
                "正在重新评估修订后概念",
            )
            state = await self._persist_evaluations(state, "feasibility_evaluations", "feasibility")
            state = await self._step(
                state,
                "aggregate_evaluations",
                "综合评价",
                94,
                aggregate_evaluations,
                "正在完成第二轮综合评价",
            )
        state = await self._step(
            state,
            "select_final_concept",
            "方案收敛",
            94,
            select_final_concept,
            "正在选择最终概念",
        )
        return state

    async def _persist_concepts(self, state: ProductWorkflowState) -> ProductWorkflowState:
        persisted = concept_repository.create_many(state["project_id"], state.get("concepts", []))
        return {**state, "concepts": persisted}

    async def _persist_evaluations(
        self,
        state: ProductWorkflowState,
        key: str,
        evaluator_type: str,
    ) -> ProductWorkflowState:
        grouped: dict[str, list[dict]] = {}
        for item in state.get(key, []):
            grouped.setdefault(item["concept_id"], []).append(item)
        persisted = []
        for concept_id, items in grouped.items():
            persisted.extend(
                evaluation_repository.create_many(
                    state["project_id"],
                    concept_id,
                    evaluator_type,
                    items,
                )
            )
        updated_state = dict(state)
        updated_state[key] = persisted
        return updated_state

    async def _step(
        self,
        state: ProductWorkflowState,
        step: str,
        step_name: str,
        progress: int,
        handler,
        message: str,
    ) -> ProductWorkflowState:
        workflow_repository.update(
            state["run_id"],
            current_step=step,
            progress=progress,
            status=WorkflowStatus.RUNNING.value,
        )
        await workflow_event_service.publish(
            WorkflowEvent(
                run_id=state["run_id"],
                step=step,
                step_name=step_name,
                progress=progress,
                message=message,
            )
        )
        next_state = await handler(state)
        if step == "rank_opportunities":
            persisted = opportunity_repository.replace_for_project(
                state["project_id"],
                next_state.get("opportunities", []),
            )
            selected = [item for item in persisted if item.get("selected")]
            next_state = {
                **next_state,
                "opportunities": persisted,
                "selected_opportunities": selected,
            }
        return next_state
