# Genie v0.6.0 release notes

## Open Ultron voice upgrade

Genie now includes a real Windows host-side voice companion adapted from `thiruking/ultron-voice` (Apache-2.0), without running a second OpenJarvis assistant.

New functionality:

- local faster-whisper speech-to-text;
- configurable `Genie` wake phrase with fuzzy STT tolerance;
- microphone quiet-speech gain;
- TTS echo-tail suppression so Genie does not answer itself;
- offline host TTS through `pyttsx3`;
- Windows microphone capture-level repair script;
- local model-free time/date/system/battery intents;
- secret, API-key, OTP/PIN and Luhn-valid card redaction before voice text reaches the model path;
- `/api/voice/status` and `/api/voice/heartbeat`;
- Voice status page in the React UI;
- selective review of all 228 public repositories under the `thiruking` account.

Genie intentionally did **not** enable Ultron's PC mutation tools or duplicate OmniRoute/OpenJarvis memory/agent services. Existing Ollama, FreeLLMAPI, Genie memory and approval boundaries remain authoritative.
