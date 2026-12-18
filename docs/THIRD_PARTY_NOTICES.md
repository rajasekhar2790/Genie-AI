# Third-party sources and notices — v0.6.0

Genie uses the projects below as provenance/inspiration for local adapters. This release does not claim ownership of their names, trademarks or upstream source. Whole third-party repositories are not bundled.

| Source | License field | Local treatment |
|---|---|---|
| [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | Apache-2.0 | Genie-native adapter; upstream implementation not vendored |
| [paperclipai/paperclip](https://github.com/paperclipai/paperclip) | MIT | Genie-native adapter; upstream implementation not vendored |
| [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio) | AGPL-3.0 | Genie-native adapter; upstream implementation not vendored |
| [open-jarvis/OpenJarvis](https://github.com/open-jarvis/OpenJarvis) | Apache-2.0 | Genie-native adapter; upstream implementation not vendored |
| [goodnight000/api-anything](https://github.com/goodnight000/api-anything) | MIT | Genie-native adapter; upstream implementation not vendored |
| [nidhinjs/prompt-master](https://github.com/nidhinjs/prompt-master) | MIT | Genie-native adapter; upstream implementation not vendored |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/AIS-OS](https://github.com/nateherkai/AIS-OS) | MIT | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/claude-code-mods](https://github.com/nateherkai/claude-code-mods) | MIT | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/token-dashboard](https://github.com/nateherkai/token-dashboard) | MIT | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/snagtime](https://github.com/nateherkai/snagtime) | MIT | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/human-speak](https://github.com/nateherkai/human-speak) | MIT | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/a-bunch-of-skills](https://github.com/nateherkai/a-bunch-of-skills) | UNVERIFIED | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/scroll-craft](https://github.com/nateherkai/scroll-craft) | MIT | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/roast-room](https://github.com/nateherkai/roast-room) | MIT | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/herk-edit-kit](https://github.com/nateherkai/herk-edit-kit) | UNVERIFIED | Genie-native adapter; upstream implementation not vendored |
| [nateherkai/hyperframes-video-pipeline](https://github.com/nateherkai/hyperframes-video-pipeline) | UNVERIFIED | Genie-native adapter; upstream implementation not vendored |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | UPSTREAM | Genie-native adapter; upstream implementation not vendored |
| [Jakeschincariol/replica-skill](https://github.com/Jakeschincariol/replica-skill) | MIT | Genie-native adapter; upstream implementation not vendored |
| [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) | MIT | Genie-native adapter; upstream implementation not vendored |
| [blader/napkin](https://github.com/blader/napkin) | MIT | Genie-native adapter; upstream implementation not vendored |
| [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | MIT | Genie-native adapter; upstream implementation not vendored |
| [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem) | Apache-2.0 | Genie-native adapter; upstream implementation not vendored |
| [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | MIT | Genie-native adapter; upstream implementation not vendored |

| [thiruking/ultron-voice](https://github.com/thiruking/ultron-voice) | Apache-2.0 | Selected voice/privacy patterns adapted into the Genie Windows host companion; whole Ultron/OpenJarvis runtime not vendored |

| [tashfeenahmed/freellmapi](https://github.com/tashfeenahmed/freellmapi) | MIT | Pinned v0.16.57 isolated Docker service plus Genie provider/skill adapter; provider keys stay in its own encrypted data store |

Claude-Mem is represented by native Genie memory behavior rather than its separate worker/database. Napkin is represented by native persistent lessons. Copyleft or unclear-license sources are especially not copied wholesale.

## License scope and release review (2026-12-18)

Genie's first-party source is Apache-2.0. The retained Ultron/OpenJarvis attribution is in the root NOTICE; its Apache-2.0 LICENSE and NOTICE were verified at the pinned Ultron commit listed in the license matrix. FreeLLMAPI's MIT license was verified at tag v0.16.57 and is reproduced in `docs/licenses/FreeLLMAPI-MIT.txt`; it remains a separately obtained service. External guidance references are not a grant of rights to upstream software. Unverified or copyleft source may not be copied into the Apache-licensed source without a separate compatibility review. Third-party packages, container images and model weights retain their own terms. This is a source-level review, not an exhaustive transitive dependency or legal certification.
