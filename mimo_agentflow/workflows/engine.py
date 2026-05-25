"""Workflow engine - orchestrates multi-agent collaboration patterns."""

from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import logging
import time

from ..agents.base import BaseAgent, AgentResult
from ..core.memory import ConversationMemory

logger = logging.getLogger(__name__)


class WorkflowType(Enum):
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    DEBATE = "debate"
    REFINE = "refine"
    PIPELINE = "pipeline"


@dataclass
class WorkflowStep:
    """A single step in a workflow."""
    name: str
    agent: BaseAgent
    prompt_template: str
    depends_on: List[str] = field(default_factory=list)


@dataclass
class WorkflowResult:
    """Result of a complete workflow execution."""
    workflow_type: str
    steps_results: List[AgentResult]
    final_output: str
    total_duration_ms: float
    total_tokens: int
    metadata: Dict[str, Any] = field(default_factory=dict)


class WorkflowEngine:
    """Executes multi-agent workflows."""

    def __init__(self, memory: Optional[ConversationMemory] = None):
        self.memory = memory or ConversationMemory()

    def sequential(
        self, agents: List[BaseAgent], task: str, prompt_templates: Optional[List[str]] = None
    ) -> WorkflowResult:
        """Execute agents sequentially, each building on the previous output."""
        start = time.time()
        results = []
        current_input = task

        for i, agent in enumerate(agents):
            prompt = prompt_templates[i] if prompt_templates and i < len(prompt_templates) else current_input
            if i > 0:
                prompt = f"前一位Agent ({agents[i-1].name}) 的输出:\n{results[-1].output}\n\n原始任务: {task}\n\n请基于以上内容继续完成你的工作。"

            logger.info(f"[Sequential] Step {i+1}/{len(agents)}: {agent.name}")
            result = agent.think(context="", question=prompt)
            results.append(result)
            current_input = result.output

        duration = (time.time() - start) * 1000
        total_tokens = sum(r.token_usage.get("total_tokens", 0) for r in results)

        return WorkflowResult(
            workflow_type="sequential",
            steps_results=results,
            final_output=results[-1].output,
            total_duration_ms=duration,
            total_tokens=total_tokens,
        )

    def parallel(
        self, agents: List[BaseAgent], task: str
    ) -> WorkflowResult:
        """Execute agents in parallel (simulated), then synthesize."""
        start = time.time()
        results = []

        for agent in agents:
            logger.info(f"[Parallel] Executing: {agent.name}")
            result = agent.think(context="", question=task)
            results.append(result)

        # Synthesize results
        synthesis_prompt = f"原始任务: {task}\n\n"
        for r in results:
            synthesis_prompt += f"=== {r.agent_name} 的分析 ===\n{r.output}\n\n"
        synthesis_prompt += "请综合以上所有分析，给出一个全面、平衡的最终结论。"

        synthesizer = agents[0]
        synthesis = synthesizer.client.chat_simple(
            "你是一位综合分析专家，擅长整合多方观点形成最佳结论。",
            synthesis_prompt,
        )

        duration = (time.time() - start) * 1000
        total_tokens = sum(r.token_usage.get("total_tokens", 0) for r in results)

        return WorkflowResult(
            workflow_type="parallel",
            steps_results=results,
            final_output=synthesis,
            total_duration_ms=duration,
            total_tokens=total_tokens,
        )

    def debate(
        self, agents: List[BaseAgent], topic: str, rounds: int = 3
    ) -> WorkflowResult:
        """Multi-agent debate: agents argue and refine positions."""
        start = time.time()
        all_results = []
        positions = {}

        for agent in agents:
            result = agent.think(
                context="",
                question=f"请就以下话题提出你的观点和论据:\n{topic}"
            )
            positions[agent.name] = result.output
            all_results.append(result)

        for round_num in range(rounds):
            logger.info(f"[Debate] Round {round_num + 1}/{rounds}")
            for agent in agents:
                others_positions = "\n".join(
                    f"**{name}** 的观点:\n{pos}\n"
                    for name, pos in positions.items()
                    if name != agent.name
                )
                rebuttal_prompt = (
                    f"话题: {topic}\n\n"
                    f"你之前的立场:\n{positions[agent.name]}\n\n"
                    f"其他Agent的观点:\n{others_positions}\n\n"
                    "请回应其他人的观点，维护或调整你的立场。"
                    "如果你被说服，可以修改你的立场。"
                )
                result = agent.think(context="", question=rebuttal_prompt)
                positions[agent.name] = result.output
                all_results.append(result)

        # Final consensus
        consensus_prompt = f"话题: {topic}\n\n各方最终立场:\n"
        for name, pos in positions.items():
            consensus_prompt += f"**{name}**:\n{pos}\n\n"
        consensus_prompt += "请综合各方论点，形成一个平衡的共识结论。"

        synthesizer = agents[0]
        consensus = synthesizer.client.chat_simple(
            "你是一位辩论主持人，擅长总结多方论点并形成共识。",
            consensus_prompt,
        )

        duration = (time.time() - start) * 1000
        total_tokens = sum(r.token_usage.get("total_tokens", 0) for r in all_results)

        return WorkflowResult(
            workflow_type="debate",
            steps_results=all_results,
            final_output=consensus,
            total_duration_ms=duration,
            total_tokens=total_tokens,
            metadata={"rounds": rounds, "positions": positions},
        )

    def iterative_refine(
        self, agent: BaseAgent, task: str, max_iterations: int = 3
    ) -> WorkflowResult:
        """Iteratively refine output until quality threshold is met."""
        start = time.time()
        results = []

        current_output = ""
        for i in range(max_iterations):
            if i == 0:
                prompt = task
            else:
                prompt = (
                    f"原始任务: {task}\n\n"
                    f"上一版本的输出:\n{current_output}\n\n"
                    f"请改进以上内容，使其更加完善。这是第 {i+1} 次迭代。"
                )

            logger.info(f"[Refine] Iteration {i+1}/{max_iterations}")
            result = agent.think(context="", question=prompt)
            results.append(result)
            current_output = result.output

            # Check quality
            quality_check = agent.client.chat_simple(
                "你是一位质量评估专家。",
                f"请评估以下内容的质量（1-10分），只回复数字:\n{current_output[:500]}"
            )
            try:
                score = int(''.join(filter(str.isdigit, quality_check[:5])))
                if score >= 8:
                    logger.info(f"[Refine] Quality score {score} reached threshold at iteration {i+1}")
                    break
            except ValueError:
                pass

        duration = (time.time() - start) * 1000
        total_tokens = sum(r.token_usage.get("total_tokens", 0) for r in results)

        return WorkflowResult(
            workflow_type="iterative_refine",
            steps_results=results,
            final_output=current_output,
            total_duration_ms=duration,
            total_tokens=total_tokens,
            metadata={"iterations": len(results)},
        )
