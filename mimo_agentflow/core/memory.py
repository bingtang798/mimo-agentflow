"""Memory management for multi-agent context sharing."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import json


@dataclass
class MemoryEntry:
    """A single memory entry."""
    agent_name: str
    role: str
    content: str
    timestamp: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_name": self.agent_name,
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }


class ConversationMemory:
    """Shared memory for multi-agent conversations."""

    def __init__(self, max_entries: int = 100):
        self.entries: List[MemoryEntry] = []
        self.max_entries = max_entries
        self._summaries: List[str] = []

    def add(self, agent_name: str, role: str, content: str, **metadata) -> MemoryEntry:
        entry = MemoryEntry(
            agent_name=agent_name,
            role=role,
            content=content,
            metadata=metadata,
        )
        self.entries.append(entry)
        if len(self.entries) > self.max_entries:
            self._compress_old_entries()
        return entry

    def get_context_window(self, last_n: int = 20) -> List[Dict[str, str]]:
        """Get recent entries as message format for API calls."""
        recent = self.entries[-last_n:]
        return [
            {"role": e.role, "content": f"[{e.agent_name}]: {e.content}"}
            for e in recent
        ]

    def get_agent_contributions(self, agent_name: str) -> List[str]:
        """Get all contributions from a specific agent."""
        return [e.content for e in self.entries if e.agent_name == agent_name]

    def get_full_transcript(self) -> str:
        lines = []
        for e in self.entries:
            lines.append(f"[{e.timestamp}] {e.agent_name} ({e.role}):\n{e.content}\n")
        return "\n".join(lines)

    def _compress_old_entries(self):
        old = self.entries[:20]
        summary = f"Previous context ({len(old)} messages): "
        summary += "; ".join(e.content[:100] for e in old)
        self._summaries.append(summary)
        self.entries = self.entries[20:]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entries": [e.to_dict() for e in self.entries],
            "summaries": self._summaries,
        }

    def clear(self):
        self.entries.clear()
        self._summaries.clear()
