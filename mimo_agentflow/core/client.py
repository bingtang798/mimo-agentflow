"""MiMo API client - OpenAI-compatible interface."""

import json
import time
import logging
from typing import List, Dict, Any, Optional, Generator
from dataclasses import dataclass, field

import requests

from .config import MiMoConfig

logger = logging.getLogger(__name__)


@dataclass
class Message:
    """Chat message."""
    role: str  # system, user, assistant
    content: str


@dataclass
class ChatResponse:
    """API response wrapper."""
    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str
    reasoning_content: Optional[str] = None
    latency_ms: float = 0.0


class MiMoClient:
    """Client for Xiaomi MiMo API (OpenAI-compatible)."""

    def __init__(self, config: Optional[MiMoConfig] = None):
        self.config = config or MiMoConfig.from_env()
        self.config.validate()
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        })
        self._total_tokens = 0
        self._total_calls = 0

    @property
    def stats(self) -> Dict[str, Any]:
        return {
            "total_tokens": self._total_tokens,
            "total_calls": self._total_calls,
        }

    def chat(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        enable_reasoning: bool = False,
    ) -> ChatResponse:
        """Send a chat completion request."""
        payload = {
            "model": model or self.config.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature or self.config.temperature,
            "max_tokens": max_tokens or self.config.max_tokens,
        }

        if enable_reasoning:
            payload["extra_body"] = {"enable_thinking": True}

        url = f"{self.config.base_url.rstrip('/')}/chat/completions"

        for attempt in range(self.config.max_retries):
            try:
                start = time.time()
                resp = self.session.post(
                    url, json=payload, timeout=self.config.timeout
                )
                latency = (time.time() - start) * 1000

                if resp.status_code == 429:
                    wait = min(2 ** attempt * 2, 30)
                    logger.warning(f"Rate limited, waiting {wait}s...")
                    time.sleep(wait)
                    continue

                resp.raise_for_status()
                data = resp.json()

                choice = data["choices"][0]
                usage = data.get("usage", {})

                self._total_tokens += usage.get("total_tokens", 0)
                self._total_calls += 1

                return ChatResponse(
                    content=choice["message"]["content"],
                    model=data.get("model", ""),
                    usage=usage,
                    finish_reason=choice.get("finish_reason", ""),
                    reasoning_content=choice["message"].get("reasoning_content"),
                    latency_ms=latency,
                )

            except requests.exceptions.Timeout:
                logger.warning(f"Request timeout (attempt {attempt + 1})")
                if attempt == self.config.max_retries - 1:
                    raise
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error: {e}")
                if attempt == self.config.max_retries - 1:
                    raise
                time.sleep(1)

        raise RuntimeError("Max retries exceeded")

    def chat_simple(self, system_prompt: str, user_input: str, **kwargs) -> str:
        """Convenience: single system + user message, returns string."""
        messages = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=user_input),
        ]
        resp = self.chat(messages, **kwargs)
        return resp.content
