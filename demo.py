"""Demo script - showcases MiMo-AgentFlow capabilities."""

import os
import sys
import json
from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mimo_agentflow.core.config import MiMoConfig
from mimo_agentflow.orchestrator.engine import Orchestrator


def demo_code_review():
    """Demo: Multi-agent code review."""
    print("=" * 60)
    print("🔍 Demo 1: Multi-Agent Code Review")
    print("=" * 60)

    code_sample = '''
def login(username, password):
    query = f"SELECT * FROM users WHERE name='{username}' AND pass='{password}'"
    result = db.execute(query)
    if result:
        return {"status": "ok", "token": username + "_token"}
    return {"status": "fail"}
'''

    task = f"请审查以下代码的安全性和质量:\n```python\n{code_sample}\n```"

    orchestrator = Orchestrator()
    report = orchestrator.execute(task)

    print(f"\n📋 结果:\n{report['result']['final_output']}")
    print(f"\n⏱ 耗时: {report['result']['total_duration_ms']/1000:.1f}s")
    print(f"📊 Token: {report['result']['total_tokens']}")
    print(f"🤖 参与Agent: {', '.join(report['plan']['agents'])}")


def demo_research():
    """Demo: Research with multi-perspective analysis."""
    print("\n" + "=" * 60)
    print("🔬 Demo 2: Multi-Perspective Research")
    print("=" * 60)

    task = "对比分析大语言模型中的 MoE (Mixture of Experts) 架构与 Dense 模型的优劣"

    orchestrator = Orchestrator()
    report = orchestrator.execute(task)

    print(f"\n📋 结果:\n{report['result']['final_output']}")
    print(f"\n⏱ 耗时: {report['result']['total_duration_ms']/1000:.1f}s")


def demo_debate():
    """Demo: Multi-agent debate on a controversial topic."""
    print("\n" + "=" * 60)
    print("💬 Demo 3: Multi-Agent Debate")
    print("=" * 60)

    topic = "AI是否会取代大部分程序员的工作？"

    from mimo_agentflow.core.client import MiMoClient
    from mimo_agentflow.agents.specialized import CoderAgent, ResearcherAgent, CriticAgent

    client = MiMoClient()
    agents = [
        CoderAgent("正方-程序员视角", client),
        ResearcherAgent("反方-研究者视角", client),
        CriticAgent("中立-批判视角", client),
    ]

    from mimo_agentflow.workflows.engine import WorkflowEngine
    engine = WorkflowEngine()
    result = engine.debate(agents, topic, rounds=2)

    print(f"\n📋 辩论结论:\n{result.final_output}")


def main():
    print("🤖 MiMo-AgentFlow Demo")
    print("Multi-Agent Collaborative Intelligence Platform\n")

    if not os.getenv("MIMO_API_KEY"):
        print("⚠️  请设置 MIMO_API_KEY 环境变量")
        print("   export MIMO_API_KEY=your_key_here")
        print("   或创建 .env 文件")
        sys.exit(1)

    demo_code_review()
    demo_research()
    demo_debate()

    print("\n✅ All demos completed!")


if __name__ == "__main__":
    main()
