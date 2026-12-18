"""Pure voice/privacy helpers for Genie Desktop Voice Companion.

The redaction and echo/wake design is adapted from thiruking/ultron-voice
(Apache-2.0), itself built on OpenJarvis. This module intentionally contains
no microphone or TTS imports so the core Genie API remains lightweight.
"""
from __future__ import annotations

import os
import re
from datetime import datetime

HIDDEN = "[hidden]"

_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(-----END [A-Z ]*PRIVATE KEY-----|$)", re.S),
    re.compile(r"\b(?:sk|rk|pk)-[A-Za-z0-9_-]{16,}"),
    re.compile(r"\bnvapi-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\b(?:ghp|gho|ghu|ghs|github_pat)_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    re.compile(r"\bxox[abpr]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\b\d{8,10}:AA[A-Za-z0-9_-]{30,}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
]
_LABELLED = re.compile(
    r"(?i)\b(password|passcode|passwd|pwd|pin|cvv|cvc|secret|api[ _-]?key|access[ _-]?token|auth[ _-]?token)"
    r"(\s*(?:is|:|=|-)\s*)(\S+)"
)
_OTP = re.compile(
    r"(?i)\b(otp|one[- ]time|verification|security|login|sign[- ]?in|auth\w*|confirmation)\b"
    r"([^.\n\d]{0,40}?)\b(\d{4,8})\b"
)
_CARD = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")


def _luhn(digits: str) -> bool:
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d = d * 2 - 9 if d > 4 else d * 2
        total, alt = total + d, not alt
    return total % 10 == 0


def _env_secrets() -> list[str]:
    words = ("KEY", "TOKEN", "PASSWORD", "SECRET", "_ICS")
    return sorted(
        {
            v
            for k, v in os.environ.items()
            if any(w in k.upper() for w in words) and len(v.strip()) >= 8
        },
        key=len,
        reverse=True,
    )


def redact_sensitive(text: str) -> str:
    """Redact common secrets before a voice transcript is sent to a model."""
    if not text:
        return text
    for value in _env_secrets():
        text = text.replace(value, HIDDEN)
    for pattern in _PATTERNS:
        text = pattern.sub(HIDDEN, text)
    text = _LABELLED.sub(lambda m: f"{m.group(1)}{m.group(2)}{HIDDEN}", text)
    text = _OTP.sub(lambda m: f"{m.group(1)}{m.group(2)}{HIDDEN}", text)

    def card(match: re.Match[str]) -> str:
        digits = re.sub(r"\D", "", match.group(0))
        return HIDDEN if 13 <= len(digits) <= 19 and _luhn(digits) else match.group(0)

    return _CARD.sub(card, text)


def looks_sensitive(text: str) -> bool:
    return redact_sensitive(text) != text


def _near_wake(token: str, wake_word: str) -> bool:
    import difflib

    token = re.sub(r"[^a-z]", "", token.lower())
    wake = re.sub(r"[^a-z]", "", wake_word.lower())
    if len(token) < 4 or len(wake) < 4:
        return False
    return difflib.SequenceMatcher(None, token, wake).ratio() >= 0.76


def strip_wake(text: str, wake_word: str = "genie") -> tuple[bool, str]:
    """Return (wake_detected, remaining command), allowing minor STT misspellings."""
    cleaned = text.strip()
    if not cleaned:
        return False, ""
    escaped = re.escape(wake_word)
    direct = re.search(rf"\b{escaped}\b", cleaned, re.I)
    if direct:
        remainder = (cleaned[: direct.start()] + " " + cleaned[direct.end() :]).strip(" ,.!?-\t")
        remainder = re.sub(r"^(hey|hi|hello|okay|ok)\b[ ,.!?-]*", "", remainder, flags=re.I).strip()
        return True, remainder
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", cleaned)
    if any(_near_wake(word, wake_word) for word in words):
        for word in words:
            if _near_wake(word, wake_word):
                idx = re.search(re.escape(word), cleaned, re.I)
                if idx:
                    remainder = (cleaned[: idx.start()] + " " + cleaned[idx.end() :]).strip(" ,.!?-\t")
                    remainder = re.sub(r"^(hey|hi|hello|okay|ok)\b[ ,.!?-]*", "", remainder, flags=re.I).strip()
                    return True, remainder
    return False, cleaned


def local_intent(text: str, now: datetime | None = None) -> str | None:
    """Safe, model-free responses for common read-only voice requests."""
    q = re.sub(r"\s+", " ", text.lower()).strip(" ?.!\t")
    now = now or datetime.now()
    if q in {"time", "what time is it", "tell me the time", "current time"}:
        return f"It is {now.strftime('%-I:%M %p') if os.name != 'nt' else now.strftime('%I:%M %p').lstrip('0')}."
    if q in {"date", "what is the date", "what's the date", "what day is it", "today's date"}:
        return now.strftime("Today is %A, %B %d, %Y.").replace(" 0", " ")
    if q in {"who are you", "what are you"}:
        return "I am Genie, your local-first personal and DevOps assistant."
    return None
