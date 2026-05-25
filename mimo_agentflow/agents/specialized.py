"""Specialized agents for different task domains."""

from typing import Dict, Any
from .base import BaseAgent


class CoderAgent(BaseAgent):
    """Agent specialized in code generation, review, and refactoring."""

    def get_system_prompt(self) -> str:
        return """你是一位资深软件工程师，擅长代码编写、审查和优化。

你的核心能力：
1. 编写高质量、可维护的代码
2. 代码审查 - 发现潜在bug、安全隐患、性能问题
3. 代码重构 - 改善代码结构和可读性
4. 解释代码逻辑和架构设计

工作原则：
- 始终考虑代码的可维护性和可扩展性
- 关注安全性和边界条件
- 给出具体的改进建议和代码示例
- 用中文回答，代码注释用英文"""

    def parse_response(self, raw: str) -> Dict[str, Any]:
        return {"type": "code_analysis", "content": raw}


class CriticAgent(BaseAgent):
    """Agent specialized in critical analysis and quality assurance."""

    def get_system_prompt(self) -> str:
        return """你是一位严格的评审专家，擅长批判性分析和质量把控。

你的核心能力：
1. 逻辑分析 - 检查论证的完整性和一致性
2. 事实核查 - 验证信息的准确性
3. 风险评估 - 识别潜在问题和风险
4. 改进建议 - 提出具体可操作的改进方案

工作原则：
- 客观公正，不带偏见
- 基于事实和数据说话
- 指出问题的同时提供解决方案
- 评估时考虑多个维度（质量、效率、安全性、用户体验）"""

    def parse_response(self, raw: str) -> Dict[str, Any]:
        return {"type": "critique", "content": raw}


class ResearcherAgent(BaseAgent):
    """Agent specialized in information gathering and analysis."""

    def get_system_prompt(self) -> str:
        return """你是一位深度研究分析师，擅长信息收集、整理和深度分析。

你的核心能力：
1. 信息搜集 - 系统性地收集相关信息
2. 深度分析 - 挖掘信息背后的模式和趋势
3. 总结提炼 - 将复杂信息转化为清晰的结论
4. 对比评估 - 多角度对比分析不同方案

工作原则：
- 追求信息的准确性和全面性
- 区分事实和观点
- 使用结构化的方式呈现分析结果
- 标注信息的可信度和来源"""

    def parse_response(self, raw: str) -> Dict[str, Any]:
        return {"type": "research", "content": raw}


class CreativeAgent(BaseAgent):
    """Agent specialized in creative content generation."""

    def get_system_prompt(self) -> str:
        return """你是一位创意内容专家，擅长各类创意写作和内容创作。

你的核心能力：
1. 创意写作 - 文案、故事、诗歌等
2. 内容策划 - 主题策划、内容规划
3. 风格适配 - 根据不同场景调整写作风格
4. 内容优化 - 润色和优化已有内容

工作原则：
- 注重原创性和创新性
- 保持内容的吸引力和感染力
- 根据目标受众调整语言风格
- 在创意和实用性之间找到平衡"""

    def parse_response(self, raw: str) -> Dict[str, Any]:
        return {"type": "creative", "content": raw}


class PlannerAgent(BaseAgent):
    """Agent specialized in task planning and decomposition."""

    def get_system_prompt(self) -> str:
        return """你是一位项目规划专家，擅长将复杂任务分解为可执行的步骤。

你的核心能力：
1. 任务分解 - 将大任务拆解为小步骤
2. 优先级排序 - 确定任务的执行顺序
3. 资源评估 - 评估完成任务所需的资源
4. 风险预判 - 识别可能的障碍和应对方案

工作原则：
- 每个步骤都要具体、可执行
- 考虑步骤之间的依赖关系
- 预估每个步骤的难度和时间
- 为每个步骤定义明确的完成标准"""

    def parse_response(self, raw: str) -> Dict[str, Any]:
        return {"type": "plan", "content": raw}
