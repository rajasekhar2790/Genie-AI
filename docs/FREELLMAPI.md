# FreeLLMAPI integration

Genie v0.6.0 retains [tashfeenahmed/freellmapi](https://github.com/tashfeenahmed/freellmapi) as an isolated local LLM gateway. The reviewed upstream license is MIT and the pinned release is `v0.16.57` (commit `3871379c4d419ce2b1e02c45c6ee14243e783bcf`).

## Security boundary

- Service: `freellmapi`
- Image: `ghcr.io/tashfeenahmed/freellmapi:v0.16.57`
- Host bind: `127.0.0.1:3001` only
- Persistent storage: `freellmapi_data`
- Provider keys: stored/encrypted by FreeLLMAPI, not copied into Genie
- Genie stores only the unified FreeLLMAPI bearer token in local `.env`
- Ollama remains independent and available for local inference

## Configure

After `docker compose up -d --build`, open `http://127.0.0.1:3001`, complete first-run setup, add provider keys, and copy the unified API key. Then run:

```bash
./scripts/configure_freellmapi.sh
```

The helper prompts without echoing the token, writes it to `.env` with mode 0600, selects `GENIE_LLM_PROVIDER=freellmapi`, and recreates only the Genie API container.

## Verify

```bash
curl http://127.0.0.1:3001/api/ping
curl -H "X-Genie-Key: $GENIE_API_TOKEN" http://127.0.0.1:8765/api/llm/status
```

Do not publish port 3001 to the Internet. FreeLLMAPI is designed as a single-user gateway. Provider free tiers and terms can change; enable only providers whose terms and reliability are acceptable to you.
