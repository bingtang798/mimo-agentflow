"""Orchestrator - the brain of the multi-agent system."""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import logging
import time

from ..core.client import MiMoClient, Message
from ..core.config import MiMoConfig
from ..core.memory import ConversationMemory
from ..agents.base import BaseAgent, AgentResult
from ..agents.specialized import (
    CoderAgent, CriticAgent, ResearcherAgent, CreativeAgent, PlannerAgent,
)
from ..workflows.engine import WorkflowEngine, WorkflowResult, WorkflowType

logger = logging.getLogger(__name__)


@dataclass
class TaskPlan:
    """Decomposed task plan."""
    original_task: str
    steps: List[Dict[str, Any]]
    selected_agents: List[str]
    workflow_type: str
    estimated_complexity: str  # low, medium, high


class Orchestrator:
    """
    Central orchestrator that:
    1. Analyzes incoming tasks
    2. Selects appropriate agents and workflow
    3. Manages execution and handoffs
    4. Synthesizes final output
    """

    def __init__(self, config: Optional[MiMoConfig] = None):
        self.config = config or MiMoConfig.from_env()
        self.client = MiMoClient(self.config)
        self.memory = ConversationMemory()
        self.engine = WorkflowEngine(self.memory)
        self.agents = self._init_agents()
        self._task_history: List[Dict[str, Any]] = []

    def _init_agents(self) -> Dict[str, BaseAgent]:
        agents = {
            "coder": CoderAgent("Coder", self.client, self.memory),
            "critic": CriticAgent("Critic", self.client, self.memory),
            "researcher": ResearcherAgent("Researcher", self.client, self.memory),
            "creative": CreativeAgent("Creative", self.client, self.memory),
            "planner": PlannerAgent("Planner", self.client, self.memory),
        }
        return agents

    def analyze_task(self, task: str) -> TaskPlan:
        """Use LLM to analyze task and create execution plan."""
        analysis_prompt = f"""分析以下任务，返回JSON格式的执行计划。

任务: {task}

请返回如下格式（只返回JSON，不要其他内容）：
{{
    "task_type": "code|research|creative|analysis|general",
    "complexity": "low|medium|high",
    "workflow": "sequential|parallel|debate|refine",
    "agents": ["agent_name1", "agent_name2"],
    "steps": [
        {{"step": 1, "description": "...", "agent": "agent_name"}},
        ...
    ],
    "reasoning": "选择这些agent和workflow的原因"
}}"""

        response = self.client.chat_simple(
            "你是一个任务分析引擎。分析用户任务，选择最合适的Agent组合和工作流程。"
            "可用的Agent: coder(代码), critic(评审), researcher(研究), creative(创意), planner(规划)"
            "可用的workflow: sequential(顺序), parallel(并行), debate(辩论), refine(迭代优化)",
            analysis_prompt,
            temperature=0.2,
        )

        # Parse JSON from response
        import json
        try:
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                plan_data = json.loads(response[json_start:json_end])
            else:
                plan_data = self._default_plan(task)
        except (json.JSONDecodeError, ValueError):
            plan_data = self._default_plan(task)

        return TaskPlan(
            original_task=task,
            steps=plan_data.get("steps", []),
            selected_agents=plan_data.get("agents", ["coder", "critic"]),
            workflow_type=plan_data.get("workflow", "sequential"),
            estimated_complexity=plan_data.get("complexity", "medium"),
        )

    def _default_plan(self, task: str) -> Dict[str, Any]:
        # Fallback heuristic plan
        task_lower = task.lower()
        if any(k in task_lower for k in ["代码", "code", "程序", "bug", "函数"]):
            return {
                "workflow": "sequential",
                "agents": ["coder", "critic"],
                "complexity": "medium",
                "steps": [
                    {"step": 1, "description": "代码分析与实现", "agent": "coder"},
                    {"step": 2, "description": "代码审查与优化", "agent": "critic"},
                ],
            }
        elif any(k in task_lower for k in ["研究", "分析", "调研", "对比"]):
            return {
                "workflow": "parallel",
                "agents": ["researcher", "critic"],
                "complexity": "medium",
                "steps": [
                    {"step": 1, "description": "信息收集与分析", "agent": "researcher"},
                    {"step": 2, "description": "分析结果验证", "agent": "critic"},
                ],
            }
        elif any(k in task_lower for k in ["写", "创作", "文案", "story", "创意"]):
            return {
                "workflow": "refine",
                "agents": ["creative", "critic"],
                "complexity": "medium",
                "steps": [
                    {"step": 1, "description": "创意内容生成", "agent": "creative"},
                    {"step": 2, "description": "内容质量评审", "agent": "critic"},
                ],
            }
        else:
            return {
                "workflow": "sequential",
                "agents": ["planner", "researcher", "critic"],
                "complexity": "high",
                "steps": [
                    {"step": 1, "description": "任务规划", "agent": "planner"},
                    {"step": 2, "description": "信息收集与分析", "agent": "researcher"},
                    {"step": 3, "description": "结果评审", "agent": "critic"},
                ],
            }

    def execute(self, task: str) -> Dict[str, Any]:
        """Main execution entry point."""
        start = time.time()
        logger.info(f"[Orchestrator] Processing task: {task[:100]}...")

        # Step 1: Analyze task
        plan = self.analyze_task(task)
        logger.info(
            f"[Orchestrator] Plan: workflow={plan.workflow_type}, "
            f"agents={plan.selected_agents}, complexity={plan.estimated_complexity}"
        )

        # Step 2: Select agents
        selected = [
            self.agents[name]
            for name in plan.selected_agents
            if name in self.agents
        ]
        if not selected:
            selected = [self.agents["coder"], self.agents["critic"]]

        # Step 3: Execute workflow
        if plan.workflow_type == "parallel":
            result = self.engine.parallel(selected, task)
        elif plan.workflow_type == "debate":
            result = self.engine.debate(selected, task, rounds=self.config.collaboration_rounds)
        elif plan.workflow_type == "refine":
            result = self.engine.iterative_refine(selected[0], task)
        else:
            result = self.engine.sequential(selected, task)

        # Step 4: Build final report
        duration = (time.time() - start) * 1000
        report = {
            "task": task,
            "plan": {
                "workflow": plan.workflow_type,
                "agents": plan.selected_agents,
                "complexity": plan.estimated_complexity,
                "steps": plan.steps,
            },
            "result": {
                "final_output": result.final_output,
                "workflow_type": result.workflow_type,
                "total_duration_ms": duration,
                "total_tokens": result.total_tokens,
                "steps_count": len(result.steps_results),
            },
            "agent_outputs": [
                {
                    "agent": r.agent_name,
                    "output": r.output[:500],
                    "reasoning_steps": len(r.reasoning_steps),
                    "duration_ms": r.duration_ms,
                }
                for r in result.steps_results
            ],
            "api_stats": self.client.stats,
        }

        self._task_history.append(report)
        return report

    def get_history(self) -> List[Dict[str, Any]]:
        return self._task_history
