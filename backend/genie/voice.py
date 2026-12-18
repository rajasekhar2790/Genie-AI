"""Runtime status for the optional host-side Genie voice companion."""
from __future__ import annotations

import threading
import time
from .config import setting

_lock = threading.Lock()
_last: dict[str, object] = {}


def heartbeat(client: str, version: str, wake_word: str, stt_model: str) -> dict:
    now = time.time()
    with _lock:
        _last.clear()
        _last.update({
            "client": client[:80],
            "version": version[:40],
            "wake_word": wake_word[:40],
            "stt_model": stt_model[:80],
            "last_seen": now,
        })
    return {"ok": True, "last_seen": now}


def status() -> dict:
    with _lock:
        last = dict(_last)
    seen = float(last.get("last_seen", 0) or 0)
    age = max(0.0, time.time() - seen) if seen else None
    connected = bool(seen and age is not None and age <= 75)
    return {
        "enabled": setting("GENIE_VOICE_ENABLED", "true").lower() in {"1", "true", "yes", "on"},
        "architecture": "windows-host-companion",
        "connected": connected,
        "last_seen_seconds_ago": round(age, 1) if age is not None else None,
        "wake_word": last.get("wake_word") or setting("GENIE_VOICE_WAKE_WORD", "genie"),
        "stt_model": last.get("stt_model") or setting("GENIE_VOICE_STT_MODEL", "tiny.en"),
        "privacy": "local microphone/STT; redaction before model request",
        "echo_tail_seconds": float(setting("GENIE_VOICE_ECHO_TAIL", "0.8")),
        "client": last.get("client"),
        "client_version": last.get("version"),
    }
