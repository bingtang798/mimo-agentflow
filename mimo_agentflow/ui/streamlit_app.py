"""Streamlit web UI for MiMo-AgentFlow."""

import streamlit as st
import json
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mimo_agentflow.core.config import MiMoConfig
from mimo_agentflow.orchestrator.engine import Orchestrator


def init_session_state():
    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = None
    if "history" not in st.session_state:
        st.session_state.history = []


def create_orchestrator(api_key: str) -> Orchestrator:
    config = MiMoConfig(api_key=api_key)
    return Orchestrator(config)


def render_sidebar():
    with st.sidebar:
        st.title("⚙️ 设置")
        api_key = st.text_input(
            "MiMo API Key",
            type="password",
            help="从 https://platform.xiaomimimo.com 获取 API Key",
        )
        st.markdown("---")
        st.markdown("### 📖 使用指南")
        st.markdown("""
        1. 输入你的 MiMo API Key
        2. 描述你的任务或问题
        3. 系统会自动选择最佳Agent组合
        4. 查看多Agent协作的推理过程
        """)
        st.markdown("---")
        st.markdown("### 🔗 相关链接")
        st.markdown("[MiMo 官网](https://mimo.xiaomi.com/)")
        st.markdown("[API 平台](https://platform.xiaomimimo.com/)")
        st.markdown("[AI Studio](https://aistudio.xiaomimimo.com)")
        return api_key


def render_result(report: dict):
    st.success("✅ 任务完成！")

    # Final output
    st.markdown("## 📋 最终结果")
    st.markdown(report["result"]["final_output"])

    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("工作流", report["plan"]["workflow"])
    col2.metric("耗时", f"{report['result']['total_duration_ms']/1000:.1f}s")
    col3.metric("Token", f"{report['result']['total_tokens']:,}")
    col4.metric("Agent数", len(report["plan"]["agents"]))

    # Agent details
    st.markdown("## 🤖 Agent 协作详情")
    for agent_output in report.get("agent_outputs", []):
        with st.expander(f"🔍 {agent_output['agent']} - {agent_output['reasoning_steps']}步推理"):
            st.markdown(agent_output["output"])
            st.caption(f"耗时: {agent_output['duration_ms']/1000:.1f}s")

    # Execution plan
    with st.expander("📊 执行计划"):
        st.json(report["plan"])


def main():
    st.set_page_config(
        page_title="MiMo-AgentFlow",
        page_icon="🤖",
        layout="wide",
    )

    st.title("🤖 MiMo-AgentFlow")
    st.markdown("**多Agent协作智能平台** — 基于 Xiaomi MiMo 的长链推理与多Agent协作系统")

    init_session_state()
    api_key = render_sidebar()

    if not api_key:
        st.info("👈 请在左侧输入 MiMo API Key 开始使用")
        st.markdown("---")
        st.markdown("### 🌟 功能特色")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("#### 🧠 长链推理\n\nAgent采用多步推理策略，先分析、再解决、后自检")
        with col2:
            st.markdown("#### 🤝 多Agent协作\n\n5种专业Agent智能组合，支持顺序/并行/辩论等工作流")
        with col3:
            st.markdown("#### 📊 透明可追溯\n\n完整记录每个Agent的推理过程和决策依据")
        return

    if st.session_state.orchestrator is None:
        st.session_state.orchestrator = create_orchestrator(api_key)

    task = st.text_area(
        "📝 描述你的任务",
        height=120,
        placeholder="例如：帮我分析这段代码的安全性问题...\n或者：对比 React 和 Vue 的技术选型...\n或者：为我的产品写一份营销文案...",
    )

    col1, col2 = st.columns([1, 4])
    with col1:
        run_button = st.button("🚀 开始执行", type="primary", use_container_width=True)

    if run_button and task:
        with st.spinner("🤖 多Agent协作中..."):
            try:
                report = st.session_state.orchestrator.execute(task)
                st.session_state.history.append(report)
                render_result(report)
            except Exception as e:
                st.error(f"执行出错: {str(e)}")

    # History
    if st.session_state.history:
        st.markdown("---")
        st.markdown("## 📚 历史记录")
        for i, h in enumerate(reversed(st.session_state.history)):
            with st.expander(f"任务 {len(st.session_state.history)-i}: {h['task'][:50]}..."):
                st.markdown(h["result"]["final_output"][:500] + "...")


if __name__ == "__main__":
    main()
