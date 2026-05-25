"""Configuration management for MiMo-AgentFlow."""

import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class MiMoConfig:
    """Configuration for MiMo API connection and agent behavior."""

    api_key: str = ""
    base_url: str = "https://api.xiaomimimo.com/v1"
    model: str = "mimo-latest"
    max_tokens: int = 4096
    temperature: float = 0.7
    timeout: int = 120
    max_retries: int = 3

    # Agent behavior
    max_reasoning_steps: int = 10
    collaboration_rounds: int = 3
    enable_chain_of_thought: bool = True

    def __post_init__(self):
        if not self.api_key:
            self.api_key = os.getenv("MIMO_API_KEY", "")
        if not self.base_url:
            self.base_url = os.getenv("MIMO_BASE_URL", self.base_url)

    @classmethod
    def from_env(cls) -> "MiMoConfig":
        return cls(
            api_key=os.getenv("MIMO_API_KEY", ""),
            base_url=os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1"),
            model=os.getenv("MIMO_MODEL", "mimo-latest"),
            max_tokens=int(os.getenv("MIMO_MAX_TOKENS", "4096")),
            temperature=float(os.getenv("MIMO_TEMPERATURE", "0.7")),
        )

    def validate(self) -> None:
        if not self.api_key:
            raise ValueError(
                "API key is required. Set MIMO_API_KEY environment variable "
                "or pass api_key to MiMoConfig."
            )
