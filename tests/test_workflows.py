"""Tests for workflow engine."""

import pytest
import sys
import os
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mimo_agentflow.core.memory import ConversationMemory
from mimo_agentflow.workflows.engine import WorkflowEngine, WorkflowType


class TestWorkflowEngine:
    def setup_method(self):
        self.engine = WorkflowEngine()

    def test_workflow_types_exist(self):
        assert WorkflowType.SEQUENTIAL.value == "sequential"
        assert WorkflowType.PARALLEL.value == "parallel"
        assert WorkflowType.DEBATE.value == "debate"
        assert WorkflowType.REFINE.value == "refine"

    def test_engine_has_memory(self):
        assert isinstance(self.engine.memory, ConversationMemory)
