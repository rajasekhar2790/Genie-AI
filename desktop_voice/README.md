# Genie Desktop Voice Companion

This companion runs **on the Windows host**, not inside Docker. That is intentional: Windows owns the microphone, speakers and desktop APIs, while the Genie API remains isolated in Docker/WSL.

Core behavior adapted from `thiruking/ultron-voice` (Apache-2.0): local faster-whisper STT, wake-phrase tolerance, quiet-microphone gain, speaker echo-tail suppression, Windows microphone-level repair, and privacy redaction before text reaches a model.

See `docs/VOICE_DESKTOP.md` for installation and security details.
