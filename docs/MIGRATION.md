# Upgrade / migration to Genie v0.6.0

Extract v0.6.0 beside the existing installation and run:

```bash
cd Genie-AI
./scripts/upgrade_v060.sh ~/test-ai/Genie-AI
```

The upgrader preserves the target `.env`, `.git`, SQLite data volume, Ollama model volume, FreeLLMAPI data volume and existing provider selection. It never uses `docker compose down -v`.

It supports a direct upgrade from the last confirmed v0.4.x installation as well as v0.5.x. It appends only missing v0.5.1 FreeLLMAPI compatibility settings and `GENIE_VOICE_*` defaults. Existing values—including `GENIE_API_TOKEN`, `GENIE_TOKEN_ENCRYPTION_KEY`, provider credentials and model/provider selection—remain unchanged.

Voice is a separate **Windows host companion**. The Docker upgrade does not install microphone drivers or host Python packages automatically. After the Docker/API upgrade, optionally run in Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_voice_windows.ps1 -FixMicLevel -WarmModel
```

The voice companion reads the existing `.env` and authenticates to the same local Genie API. No second Genie/OpenJarvis deployment is created.
