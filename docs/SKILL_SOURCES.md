# Installed skill sources

Genie 0.5.1 loads the skill adapters in `manifest/installed_skills.json` into the runtime router. The adapter text is original Genie implementation; upstream source bundles are not blindly executed.

| Source | License reference | Genie integration |
|---|---|---|
| https://github.com/vercel-labs/agent-browser | Apache-2.0 | native-adapter |
| https://github.com/paperclipai/paperclip | MIT | native-adapter |
| https://github.com/debpalash/VoiceStudio | AGPL-3.0 | native-adapter |
| https://github.com/open-jarvis/OpenJarvis | Apache-2.0 | native-adapter |
| https://github.com/goodnight000/api-anything | MIT | native-adapter |
| https://github.com/nidhinjs/prompt-master | MIT | native-adapter |
| https://github.com/emilkowalski/skills | MIT | native-adapter |
| https://github.com/nateherkai/AIS-OS | MIT | native-adapter |
| https://github.com/nateherkai/claude-code-mods | MIT | native-adapter |
| https://github.com/nateherkai/token-dashboard | MIT | native-service |
| https://github.com/nateherkai/snagtime | MIT | native-adapter |
| https://github.com/nateherkai/human-speak | MIT | native-adapter |
| https://github.com/nateherkai/a-bunch-of-skills | UNVERIFIED | native-adapter |
| https://github.com/nateherkai/scroll-craft | MIT | native-adapter |
| https://github.com/nateherkai/roast-room | MIT | native-adapter |
| https://github.com/nateherkai/herk-edit-kit | UNVERIFIED | native-adapter |
| https://github.com/nateherkai/hyperframes-video-pipeline | UNVERIFIED | native-adapter |
| https://github.com/remotion-dev/skills | UPSTREAM | native-skill-suite |
| https://github.com/Jakeschincariol/replica-skill | MIT | native-skill-suite |
| https://github.com/Jakeschincariol/founder-skill | MIT | native-skill-suite |
| https://github.com/blader/napkin | MIT | native-service |
| https://github.com/DietrichGebert/ponytail | MIT | native-skill-suite |
| https://github.com/thedotmack/claude-mem | Apache-2.0 | native-service |
| https://github.com/VoltAgent/awesome-design-md | MIT | native-skill |

## Important distinction

Installed skill means its workflow can be selected by Genie and injected into the model context. It does **not** mean every upstream standalone application, CLI, model, browser binary, payment service, Android component or renderer is installed inside the container. Those runtimes remain separate dependencies and require explicit integration.
