#!/usr/bin/env python3
"""Windows host-side voice companion for Genie.

Audio stays on the host. faster-whisper performs local STT; only a redacted
text command is sent to the authenticated Genie API. The design incorporates
reviewed Apache-2.0 concepts from thiruking/ultron-voice: local wake phrase,
echo-tail suppression, quiet-mic gain, local instant intents and mic repair.
"""
from __future__ import annotations

import argparse
import os
import queue
import re
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from genie.voice_logic import local_intent, redact_sensitive, strip_wake  # noqa: E402
from genie.voice_timer import VoiceTimer  # noqa: E402

VERSION = "0.6.0"
DEFAULT_API = "http://127.0.0.1:8765"
SR = 16000
CHUNK = 1280
ECHO_TAIL = float(os.getenv("GENIE_VOICE_ECHO_TAIL", "0.8"))


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    allowed_prefixes = ("GENIE_",)
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key.startswith(allowed_prefixes) and key not in os.environ:
            os.environ[key] = value.strip()


def rms(chunk) -> float:
    import numpy as np

    x = chunk.astype(np.float32)
    return float(np.sqrt(np.mean(x * x))) if x.size else 0.0


def gain(audio):
    import numpy as np

    if not audio.size:
        return audio
    peak = float(np.abs(audio).max())
    if peak <= 0:
        return audio
    if peak < 0.004 or peak >= 0.28:
        return audio
    return (audio.astype(np.float32) * min(0.28 / peak, 24.0)).astype(np.float32)


def pick_mic(wanted: str = "") -> int | None:
    import sounddevice as sd

    devices = list(sd.query_devices())
    candidates = [(i, d) for i, d in enumerate(devices) if d.get("max_input_channels", 0) > 0]
    virtual = re.compile(r"virtual|oculus|vad|stereo mix|sound mapper|cable|voicemeeter", re.I)
    if wanted:
        hit = next((i for i, d in candidates if wanted.lower() in d["name"].lower()), None)
        if hit is not None:
            return hit
    default = sd.default.device[0]
    if isinstance(default, int) and default >= 0 and default < len(devices) and not virtual.search(devices[default]["name"]):
        return default
    return next((i for i, d in candidates if not virtual.search(d["name"])), None)


def list_mics() -> list[str]:
    import sounddevice as sd

    return [d["name"] for d in sd.query_devices() if d.get("max_input_channels", 0) > 0]


class Mouth:
    def __init__(self) -> None:
        import pyttsx3

        self._engine = pyttsx3.init()
        rate = int(os.getenv("GENIE_VOICE_TTS_RATE", "175"))
        self._engine.setProperty("rate", rate)
        self._q: queue.Queue[str] = queue.Queue()
        self._busy = False
        self.last_spoke = 0.0
        threading.Thread(target=self._loop, daemon=True, name="genie-mouth").start()

    @property
    def speaking(self) -> bool:
        return self._busy or not self._q.empty()

    def say(self, text: str) -> None:
        if text.strip():
            self._q.put(text.strip())

    def _loop(self) -> None:
        while True:
            text = self._q.get()
            self._busy = True
            try:
                self._engine.say(text)
                self._engine.runAndWait()
            finally:
                self._busy = False
                self.last_spoke = time.time()


class GenieClient:
    def __init__(self, base_url: str, token: str, domain: str = "personal") -> None:
        import httpx

        self.httpx = httpx
        self.base = base_url.rstrip("/")
        self.token = token
        self.domain = domain
        self.conversation_id: str | None = None

    @property
    def headers(self) -> dict[str, str]:
        return {"X-Genie-Key": self.token}

    def heartbeat(self, wake_word: str, stt_model: str) -> None:
        try:
            self.httpx.post(
                self.base + "/api/voice/heartbeat",
                headers=self.headers,
                json={"client": "genie-desktop-voice", "version": VERSION, "wake_word": wake_word, "stt_model": stt_model},
                timeout=4,
            ).raise_for_status()
        except Exception:
            pass

    def ask(self, text: str) -> str:
        safe = redact_sensitive(text)
        response = self.httpx.post(
            self.base + "/api/chat",
            headers=self.headers,
            json={"message": safe, "domain": self.domain, "conversation_id": self.conversation_id},
            timeout=180,
        )
        response.raise_for_status()
        data = response.json()
        self.conversation_id = data.get("conversation_id") or self.conversation_id
        return str(data.get("answer") or "")

    def status(self) -> dict:
        r = self.httpx.get(self.base + "/api/voice/status", headers=self.headers, timeout=5)
        r.raise_for_status()
        return r.json()


class Listener:
    def __init__(self, model_name: str, mouth: Mouth, mic: str = "") -> None:
        from faster_whisper import WhisperModel

        cores = os.cpu_count() or 4
        self.model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=max(2, min(6, cores)))
        self.mouth = mouth
        self.device = pick_mic(mic)
        self.noise = 300.0

    def transcribe(self, audio) -> str:
        segments, _ = self.model.transcribe(
            gain(audio), language="en", beam_size=3, vad_filter=True,
            initial_prompt="Genie. Personal assistant. DevOps. Kubernetes. Spark. Gmail. Calendar."
        )
        return " ".join(s.text for s in segments).strip()

    def utterances(self) -> Iterable[str]:
        import numpy as np
        import sounddevice as sd

        from collections import deque
        pre = deque(maxlen=5)
        with sd.InputStream(samplerate=SR, channels=1, dtype="int16", blocksize=CHUNK, device=self.device) as stream:
            while True:
                chunk = stream.read(CHUNK)[0][:, 0]
                if self.mouth.speaking or time.time() - self.mouth.last_spoke < ECHO_TAIL:
                    pre.clear()
                    continue
                level = rms(chunk)
                loud = level > max(self.noise * 2.2, 700)
                if not loud:
                    pre.append(chunk)
                    self.noise = self.noise * 0.98 + level * 0.02
                    continue
                frames = [*pre, chunk]
                pre.clear()
                quiet = 0
                start = time.time()
                while time.time() - start < 18 and quiet < 10:
                    c = stream.read(CHUNK)[0][:, 0]
                    frames.append(c)
                    lv = rms(c)
                    quiet = quiet + 1 if lv < max(self.noise * 1.8, 260) else 0
                audio = np.concatenate(frames).astype(np.float32) / 32768.0
                audio = np.concatenate([audio, np.zeros(SR // 4, np.float32)])
                text = self.transcribe(audio)
                if text:
                    yield text


def fix_mic_level() -> None:
    if os.name != "nt":
        print("Microphone level repair is Windows-only.")
        return
    script = Path(__file__).with_name("mic_level.ps1")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)], check=False)


def system_intent(text: str) -> str | None:
    base = local_intent(text)
    if base:
        return base
    q = text.lower().strip(" ?.!\t")
    if q in {"system status", "computer status", "cpu and memory", "cpu and ram", "how is my computer"}:
        import psutil

        mem = psutil.virtual_memory()
        return f"CPU is {psutil.cpu_percent(0.25):.0f} percent. Memory usage is {mem.percent:.0f} percent."
    if q in {"battery", "battery status", "what is my battery"}:
        import psutil

        battery = psutil.sensors_battery()
        if battery is None:
            return "I cannot read a battery on this computer."
        charging = " and charging" if battery.power_plugged else ""
        return f"Battery is at {battery.percent:.0f} percent{charging}."
    return None


def heartbeat_loop(client: GenieClient, wake_word: str, stt_model: str) -> None:
    while True:
        client.heartbeat(wake_word, stt_model)
        time.sleep(20)


def main() -> int:
    parser = argparse.ArgumentParser(description="Local-first Windows voice companion for Genie")
    parser.add_argument("--env", default=str(ROOT / ".env"), help="Genie .env path")
    parser.add_argument("--api", default="", help="Override Genie API URL")
    parser.add_argument("--wake", default="", help="Override wake word")
    parser.add_argument("--model", default="", help="faster-whisper model")
    parser.add_argument("--mic", default="", help="Substring of microphone name")
    parser.add_argument("--list-mics", action="store_true")
    parser.add_argument("--fix-mic-level", action="store_true")
    parser.add_argument("--health", action="store_true")
    parser.add_argument("--once", default="", help="Send one text command without microphone input")
    args = parser.parse_args()

    load_env_file(Path(args.env))
    token = os.getenv("GENIE_API_TOKEN", "")
    if not token:
        print("GENIE_API_TOKEN is missing. Point --env to your existing Genie .env.", file=sys.stderr)
        return 2
    api = args.api or os.getenv("GENIE_VOICE_API_URL", DEFAULT_API)
    wake_word = args.wake or os.getenv("GENIE_VOICE_WAKE_WORD", "genie")
    model = args.model or os.getenv("GENIE_VOICE_STT_MODEL", "tiny.en")
    domain = os.getenv("GENIE_VOICE_DOMAIN", "personal")
    client = GenieClient(api, token, domain)

    if args.list_mics:
        for item in list_mics():
            print(item)
        return 0
    if args.fix_mic_level:
        fix_mic_level()
    if args.health:
        print(client.status())
        return 0
    if args.once:
        local = system_intent(args.once)
        print(local if local else client.ask(args.once))
        return 0

    mouth = Mouth()
    timer = VoiceTimer(mouth.say)
    listener = Listener(model, mouth, args.mic or os.getenv("GENIE_VOICE_MIC", ""))
    threading.Thread(target=heartbeat_loop, args=(client, wake_word, model), daemon=True).start()
    print(f"Genie voice online. Say '{wake_word}' followed by your request. STT={model}; API={api}")
    mouth.say("Genie voice is online.")
    waiting_for_command = False
    for heard in listener.utterances():
        if waiting_for_command:
            command = heard.strip()
            waiting_for_command = False
        else:
            hit, command = strip_wake(heard, wake_word)
            if not hit:
                continue
            if not command:
                mouth.say("Yes?")
                waiting_for_command = True
                continue
        if command.lower().strip(" .!?") in {"stop", "cancel", "never mind", "nevermind"}:
            mouth.say("Cancelled.")
            continue
        local = timer.handle(command) or system_intent(command)
        if local:
            mouth.say(local)
            continue
        try:
            answer = client.ask(command)
            mouth.say(answer or "I did not get an answer.")
        except Exception as exc:
            print(f"Genie request failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            mouth.say("I cannot reach the Genie API right now.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
