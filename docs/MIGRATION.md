# Migrating an existing local deployment to Genie

A rename of the Python module, Docker Compose project, environment keys and SQLite filename is **not** a data migration. To preserve existing conversation history and OAuth tokens, follow an explicit, backed-up procedure. Fresh installations do not need this.

1. **Stop the legacy stack**. Back up its SQLite volume and keep the old `.env` in a secure location. Do not delete any legacy volume.
2. Run `./scripts/setup.sh` in the new Genie tree. It generates new `GENIE_*` values.
3. If you need the old Gmail/Calendar token store, copy the former encryption key into `GENIE_TOKEN_ENCRYPTION_KEY`. **Do not rotate it until tokens have been reconnected.** Otherwise the encrypted credentials will be unreadable.
4. While services are stopped, copy the legacy SQLite DB into the new `genie_genie_data` volume as `/data/genie.sqlite3`, then set ownership to the container's UID 10001. This requires an explicit local Docker command appropriate to your host and actual legacy volume names.
5. Start the Genie services; verify conversations, connections, and worker status before removing legacy resources.
6. Update Google OAuth redirect configuration to `http://127.0.0.1:8765/api/google/callback`. Re-consent if necessary.
7. **Never use `docker compose down -v` on an unbacked-up system.** It deletes persistent volumes.

This repository intentionally ships no legacy archive or hidden migration process, so it cannot silently modify an old instance.
