# Troubleshooting Genie

| Problem | Check | Fix |
|---|---|---|
| UI not reachable | `docker compose ps`, web logs | Use `http://127.0.0.1:8787` on the Docker host |
| API key rejected | `.env` and `GENIE_API_TOKEN` | Paste token exactly; restart API if env changed |
| Model responds 503 | `docker compose logs ollama` and `ollama list` | Pull `llama3.2:3b` or set a model you have downloaded |
| Cannot connect Google | Google OAuth consent and redirect URI | Register `http://127.0.0.1:8765/api/google/callback` |
| OAuth seems disconnected after redirect | UI session secret is kept only in memory | Re-enter your API token and check Connections |
| Upstream checks fail | Worker logs, GitHub connectivity | Configure `GITHUB_TOKEN` if rate limited; network still required |
| Node build fails | Node version, npm access | Use Node 22 and run `npm install --prefix frontend` |
| DB read errors after migration | `GENIE_DB` path, file permissions | Stop services, back up volume, verify user UID and file ownership |
| Login/connection works only on Docker computer | Ports bind to localhost | Use an authenticated VPN/TLS deployment; never raw public ports |

## Useful commands

```bash
docker compose ps
docker compose logs --tail=100 api web worker ollama
python3 -m pytest -q tests
docker compose config
```

If logs contain personal information, remove those values before sharing them.
