"""Example: Multi-agent code review pipeline."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mimo_agentflow.core.config import MiMoConfig
from mimo_agentflow.core.client import MiMoClient
from mimo_agentflow.agents.specialized import CoderAgent, CriticAgent
from mimo_agentflow.workflows.engine import WorkflowEngine


def run_code_review(code: str, language: str = "python"):
    """Run a multi-agent code review on the given code."""
    client = MiMoClient(MiMoConfig.from_env())
    engine = WorkflowEngine()

    coder = CoderAgent("CodeAnalyzer", client)
    critic = CriticAgent("SecurityReviewer", client)

    task = f"请审查以下{language}代码:\n```{language}\n{code}\n```"

    result = engine.sequential(
        agents=[coder, critic],
        task=task,
    )

    return result


if __name__ == "__main__":
    sample = '''
def process_user_input(user_input):
    exec(user_input)
    return "Done"
'''
    result = run_code_review(sample)
    print(result.final_output)
