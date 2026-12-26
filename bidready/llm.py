"""The only place a language model is touched. Everything else is plain code, so swapping the model
(VNPT SmartBot Advanced, local Qwen, ...) means changing one adapter."""
from __future__ import annotations
import json
from typing import Protocol


class LLM(Protocol):
    def complete_json(self, system: str, user: str) -> str:
        """Return a JSON string only (no prose)."""


class MockLLM:
    """Deterministic stand-in used in tests and before the VNPT key is available."""
    def __init__(self, replies: list[str]):
        self.replies, self.calls = list(replies), []

    def complete_json(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        return self.replies.pop(0)


class VNPTSmartBot:
    """TODO(Round 2): wire to SmartBot Advanced once the API key and docs are available.
    Open questions: structured output support, rate limit, per-call cost, how page numbers are returned."""
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key

    def complete_json(self, system: str, user: str) -> str:
        raise NotImplementedError("VNPT SmartBot Advanced adapter not wired yet (waiting for the Round 2 key)")


def parse_json_strict(raw: str):
    """The model must return raw JSON only; anything else is an error (-> Needs Clarification upstream)."""
    return json.loads(raw.strip())
