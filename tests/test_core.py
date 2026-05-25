"""Tests for core modules."""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mimo_agentflow.core.config import MiMoConfig
from mimo_agentflow.core.memory import ConversationMemory, MemoryEntry


class TestMiMoConfig:
    def test_default_config(self):
        config = MiMoConfig(api_key="test-key")
        assert config.base_url == "https://api.xiaomimimo.com/v1"
        assert config.model == "mimo-latest"
        assert config.max_tokens == 4096
        assert config.temperature == 0.7

    def test_validate_raises_without_key(self):
        config = MiMoConfig(api_key="")
        with pytest.raises(ValueError, match="API key is required"):
            config.validate()

    def test_custom_config(self):
        config = MiMoConfig(
            api_key="test",
            model="mimo-v2",
            temperature=0.5,
        )
        assert config.model == "mimo-v2"
        assert config.temperature == 0.5


class TestConversationMemory:
    def test_add_entry(self):
        mem = ConversationMemory()
        entry = mem.add("TestAgent", "user", "hello")
        assert entry.agent_name == "TestAgent"
        assert entry.content == "hello"
        assert len(mem.entries) == 1

    def test_context_window(self):
        mem = ConversationMemory()
        mem.add("Agent1", "user", "msg1")
        mem.add("Agent2", "assistant", "msg2")
        ctx = mem.get_context_window(last_n=10)
        assert len(ctx) == 2
        assert "Agent1" in ctx[0]["content"]

    def test_agent_contributions(self):
        mem = ConversationMemory()
        mem.add("A", "user", "hello")
        mem.add("B", "assistant", "hi")
        mem.add("A", "user", "how are you")
        contributions = mem.get_agent_contributions("A")
        assert len(contributions) == 2

    def test_clear(self):
        mem = ConversationMemory()
        mem.add("A", "user", "msg")
        mem.clear()
        assert len(mem.entries) == 0

    def test_full_transcript(self):
        mem = ConversationMemory()
        mem.add("Agent", "user", "test message")
        transcript = mem.get_full_transcript()
        assert "Agent" in transcript
        assert "test message" in transcript


class TestMemoryEntry:
    def test_timestamp_auto_set(self):
        entry = MemoryEntry(agent_name="test", role="user", content="hello")
        assert entry.timestamp != ""

    def test_to_dict(self):
        entry = MemoryEntry(agent_name="test", role="user", content="hello")
        d = entry.to_dict()
        assert d["agent_name"] == "test"
        assert d["content"] == "hello"
