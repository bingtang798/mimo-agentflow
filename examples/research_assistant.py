"""Example: Research assistant with multi-agent analysis."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mimo_agentflow.core.config import MiMoConfig
from mimo_agentflow.core.client import MiMoClient
from mimo_agentflow.agents.specialized import ResearcherAgent, CriticAgent
from mimo_agentflow.workflows.engine import WorkflowEngine


def run_research(topic: str):
    """Run multi-agent research on a topic."""
    client = MiMoClient(MiMoConfig.from_env())
    engine = WorkflowEngine()

    researcher = ResearcherAgent("DeepResearcher", client)
    critic = CriticAgent("FactChecker", client)

    result = engine.parallel(
        agents=[researcher, critic],
        task=f"请深入研究以下主题并提供全面分析:\n{topic}",
    )

    return result


if __name__ == "__main__":
    result = run_research("2024年大语言模型技术发展趋势")
    print(result.final_output)
