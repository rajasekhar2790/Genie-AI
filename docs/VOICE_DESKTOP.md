# Genie Windows Voice Companion — v0.6.0

Genie v0.6.0 adds a real host-side voice runtime rather than a prompt-only voice skill. The design is adapted from [`thiruking/ultron-voice`](https://github.com/thiruking/ultron-voice) (Apache-2.0), which is itself built on OpenJarvis.

## Why the microphone runtime is outside Docker

The existing Genie API/Web/worker/Ollama/FreeLLMAPI stack remains in Docker/WSL. The microphone, Windows audio endpoint, SAPI-compatible offline TTS and future desktop automation belong to the Windows host. Running a second full Ultron/OpenJarvis server would duplicate memory, routing, approval logic and ports, so Genie keeps one brain and uses a small authenticated companion.

```text
Windows microphone
  -> local VAD + faster-whisper
  -> wake phrase: "Genie"
  -> local secret/OTP/card redaction
  -> local instant intents (time/date/system status)
  -> authenticated text request to 127.0.0.1:8765/api/chat
  -> offline host TTS
```

Microphone audio is not uploaded by the companion. Only redacted transcript text is sent to Genie. Whatever LLM provider you configure in Genie may then receive that text according to the existing provider configuration.

## Install on Windows

From the Genie directory in **PowerShell**:

```powershell
.\scripts\setup_voice_windows.ps1 -WarmModel
```

Run setup again after upgrading from the bundled client. The launcher downloads [Genie-Voice](https://github.com/rajasekhar2790/Genie-Voice) at a pinned commit, verifies its SHA-256 checksums and installs the host dependencies inside `.venv-voice`. Stop any previous client first. The optional `-FixMicLevel` flag unmutes the microphone and sets its level to 100%. It does not overwrite `.env` or your Docker volumes.

List available microphones:

```powershell
.\.venv-voice\Scripts\python.exe .\desktop_voice\genie_voice.py --list-mics
```

Start the companion:

```powershell
.\.venv-voice\Scripts\python.exe .\desktop_voice\genie_voice.py
```

Check the authenticated backend heartbeat:

```powershell
.\.venv-voice\Scripts\python.exe .\desktop_voice\genie_voice.py --health
```

## Configuration

The companion reads the existing Genie `.env` but only imports variables beginning with `GENIE_`.

- `GENIE_VOICE_WAKE_WORD=genie`
- `GENIE_VOICE_STT_MODEL=tiny.en`
- `GENIE_VOICE_API_URL=http://127.0.0.1:8765`
- `GENIE_VOICE_DOMAIN=personal`
- `GENIE_VOICE_ECHO_TAIL=0.8`
- `GENIE_VOICE_TTS_RATE=175`
- `GENIE_VOICE_MIC=` optional microphone-name substring

Use a larger faster-whisper model (for example `base.en`) if accuracy matters more than wake latency.

## Safety changes adopted from Ultron

1. **Echo suppression:** microphone frames are ignored while Genie is speaking and during the post-speech echo tail.
2. **Quiet microphone gain:** unusually quiet speech is normalized before transcription without amplifying already-loud audio.
3. **Sensitive-text redaction:** private keys, common API key formats, labeled passwords/PIN/CVV values, OTPs and Luhn-valid payment-card numbers are replaced with `[hidden]` before a model-bound voice request.
4. **No desktop mutation in v0.6.0:** Ultron contains PC-control tools, but Genie deliberately does not enable them yet. Future desktop writes must use Genie's explicit approval model.
5. **No second model gateway:** Ultron's OmniRoute path is not installed because Genie already has Ollama + FreeLLMAPI/provider routing.

## Attribution

Reviewed upstream: `thiruking/ultron-voice`, Apache License 2.0. Genie adapts selected voice/privacy patterns; it does not vendor the whole Open Ultron/OpenJarvis runtime.

## Local countdown

With the Windows companion running, say “Genie, set a timer for five minutes.” Ask “Genie, timer status” or say “Genie, cancel timer.” The companion speaks the alert locally. These commands bypass the chat model.

One timer can run at a time. Use whole seconds, minutes or hours up to 24 hours. Use digits or spoken numbers from one through twenty. Keep the computer awake and the companion running. Closing it clears the timer. Web chat and the one-shot CLI cannot schedule a countdown.

The timer is an independent Genie implementation inspired by the [OpenUltron Android feature list](https://github.com/codeWithNitish01/OpenUltron/tree/881ddba9c5fd29bb017a0e80c9a455c2aa47b849). Genie tracks the original project separately from the voice fork. No Pilot permissions or Android software are required.
