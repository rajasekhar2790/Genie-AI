# ultron-local-voice

Operate the local-first Genie Windows voice companion

## Source

- https://github.com/thiruking/ultron-voice
- License: Apache-2.0

## Genie guidance

Keep microphone capture and speech-to-text local. Use the host companion heartbeat to distinguish configured from connected. Prefer model-free local intents for time/date/system status and never claim the microphone is active unless the companion reports a recent heartbeat. The running Windows companion supports one local countdown. Say "Genie, set a timer for five minutes", "Genie, timer status", or "Genie, cancel timer". Chat cannot start a host timer.
