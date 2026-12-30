"""
FYP-33: AI provider adapter.

Decouples the app from any one AI vendor. `identify_weed()` is the only
thing the rest of the app calls; swapping Gemini for another vendor (or
a local model) means adding a new subclass here, not touching the router.
"""
from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..core.config import settings


@dataclass
class IdentificationResult:
    weed_name: str
    confidence: float


class AIProvider(ABC):
    @abstractmethod
    def identify_weed(self, image_bytes: bytes) -> IdentificationResult:
        """Return a best-guess weed name and a 0-1 confidence for a photo."""


class GeminiProvider(AIProvider):
    """Calls Google's Gemini API. Needs GEMINI_API_KEY to be set."""

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    def identify_weed(self, image_bytes: bytes) -> IdentificationResult:
        import base64

        import requests

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.api_key}"
        )
        prompt = (
            "You are a weed-identification assistant for Pakistani field crops. "
            "Reply with exactly two lines: the common weed name, then a confidence "
            "between 0 and 1."
        )
        body = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(image_bytes).decode()}},
                ]
            }]
        }
        try:
            resp = requests.post(url, json=body, timeout=20)
            resp.raise_for_status()
            text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        except (requests.Timeout, requests.RequestException, KeyError, IndexError):
            # The AI service is slow, unreachable, or returned something we
            # can't parse -- degrade gracefully instead of failing the request.
            return IdentificationResult(weed_name="Unknown weed", confidence=0.0)
        return _parse_identification(text)


class StubProvider(AIProvider):
    """Deterministic fallback with no network calls, used when no AI
    provider is configured (classroom/offline demos, and the test suite)."""

    def identify_weed(self, image_bytes: bytes) -> IdentificationResult:
        return IdentificationResult(weed_name="Unknown weed", confidence=0.0)


def _parse_identification(text: str) -> IdentificationResult:
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    name = lines[0] if lines else "Unknown weed"
    confidence = 0.0
    if len(lines) > 1:
        try:
            confidence = float(lines[1])
        except ValueError:
            confidence = 0.0
    return IdentificationResult(weed_name=name, confidence=confidence)


def get_ai_provider() -> AIProvider:
    if settings.AI_PROVIDER == "gemini" and settings.GEMINI_API_KEY:
        return GeminiProvider(api_key=settings.GEMINI_API_KEY, model=settings.GEMINI_MODEL)
    return StubProvider()
