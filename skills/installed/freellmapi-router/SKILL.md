# FreeLLMAPI Router

Source: https://github.com/tashfeenahmed/freellmapi
License: MIT
Pinned integration release: v0.16.57

## Genie behavior
- Use FreeLLMAPI as an isolated OpenAI-compatible gateway, not embedded application code.
- Keep upstream provider credentials inside FreeLLMAPI; Genie only needs its unified bearer token.
- Report provider/model health and quotas only from observed gateway data.
- Do not expose the gateway beyond localhost by default.
- Keep Ollama available as Genie's independent local model path.
