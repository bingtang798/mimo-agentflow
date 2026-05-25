"""Base agent class with chain-of-thought reasoning."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import logging
import time

from ..core.client import MiMoClient, Message
from ..core.memory import ConversationMemory, MemoryEntry

logger = logging.getLogger(__name__)


@dataclass
class AgentResult:
    """Result from an agent execution."""
    agent_name: str
    output: str
    reasoning_steps: List[str] = field(default_factory=list)
    confidence: float = 0.0
    token_usage: Dict[str, int] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    duration_ms: float = 0.0


class BaseAgent(ABC):
    """Abstract base class for all agents."""

    def __init__(
        self,
        name: str,
        client: MiMoClient,
        memory: Optional[ConversationMemory] = None,
        system_prompt: str = "",
        enable_cot: bool = True,
    ):
        self.name = name
        self.client = client
        self.memory = memory or ConversationMemory()
        self.system_prompt = system_prompt
        self.enable_cot = enable_cot

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the agent's system prompt."""
        return self.system_prompt

    @abstractmethod
    def parse_response(self, raw: str) -> Dict[str, Any]:
        """Parse the raw LLM response into structured output."""
        pass

    def think(self, context: str, question: str) -> AgentResult:
        """Execute chain-of-thought reasoning."""
        start = time.time()
        reasoning_steps = []

        # Step 1: Analyze the problem
        analysis_prompt = (
            f"Context:\n{context}\n\n"
            f"Task: {question}\n\n"
            "请先分析这个问题的关键点，列出你需要考虑的因素。"
            "用简洁的要点回答。"
        )
        analysis = self.client.chat_simple(
            self.get_system_prompt(), analysis_prompt, temperature=0.3
        )
        reasoning_steps.append(f"**分析阶段**:\n{analysis}")

        # Step 2: Generate solution
        solution_prompt = (
            f"原始问题: {question}\n\n"
            f"分析结果:\n{analysis}\n\n"
            f"对话历史:\n{context}\n\n"
            "基于以上分析，请给出你的完整回答。"
        )
        solution = self.client.chat(
            [
                Message(role="system", content=self.get_system_prompt()),
                Message(role="user", content=solution_prompt),
            ],
            temperature=0.7,
        )
        reasoning_steps.append(f"**解决方案**:\n{solution.content}")

        # Step 3: Self-critique (if enabled)
        final_output = solution.content
        if self.enable_cot:
            critique_prompt = (
                f"问题: {question}\n"
                f"你的回答:\n{solution.content}\n\n"
                "请检查你的回答是否完整、准确。如果有问题请指出，"
                "如果没问题请回复'回答质量良好'。简洁回复。"
            )
            critique = self.client.chat_simple(
                self.get_system_prompt(), critique_prompt, temperature=0.2
            )
            reasoning_steps.append(f"**自我检查**:\n{critique}")

            if "回答质量良好" not in critique and len(critique) > 50:
                refine_prompt = (
                    f"原始问题: {question}\n"
                    f"你的回答:\n{solution.content}\n"
                    f"检查反馈:\n{critique}\n\n"
                    "请根据反馈改进你的回答。"
                )
                refined = self.client.chat_simple(
                    self.get_system_prompt(), refine_prompt
                )
                final_output = refined
                reasoning_steps.append(f"**优化后**:\n{refined}")

        duration = (time.time() - start) * 1000

        result = AgentResult(
            agent_name=self.name,
            output=final_output,
            reasoning_steps=reasoning_steps,
            confidence=0.85,
            token_usage=solution.usage,
            duration_ms=duration,
        )

        self.memory.add(
            agent_name=self.name,
            role="assistant",
            content=final_output,
            reasoning_steps=len(reasoning_steps),
        )

        return result

    def respond(self, user_input: str) -> AgentResult:
        """Simple response without explicit reasoning chain."""
        start = time.time()
        context = self.memory.get_full_transcript()
        messages = [
            Message(role="system", content=self.get_system_prompt()),
        ]
        if context:
            messages.append(Message(role="user", content=f"对话历史:\n{context}"))
        messages.append(Message(role="user", content=user_input))

        resp = self.client.chat(messages)

        self.memory.add(agent_name=self.name, role="user", content=user_input)
        self.memory.add(agent_name=self.name, role="assistant", content=resp.content)

        duration = (time.time() - start) * 1000
        return AgentResult(
            agent_name=self.name,
            output=resp.content,
            token_usage=resp.usage,
            duration_ms=duration,
        )
