"""Install only the reviewed VoiceStudio agent skill for the current user."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

REVISION = "2d3d5067b164a4e6859b1790c56a10bb6ffa2338"
URL = f"https://raw.githubusercontent.com/debpalash/VoiceStudio/{REVISION}/skills/voicestudio/SKILL.md"
DIGEST = "619b1c90992d453f23a402f4847d86bcd33eb6621d3182056ef2c9ec34cd0d1e"


def install(target):
    if target.exists():
        if sha256(target.read_bytes()).hexdigest() == DIGEST:
            return "Already installed"
        raise SystemExit(f"Preserving existing skill at {target}. Review it before replacing.")
    with urlopen(URL, timeout=30) as response:
        data = response.read(65536)
    if sha256(data).hexdigest() != DIGEST:
        raise SystemExit("VoiceStudio skill checksum mismatch. Nothing installed.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as output:
        output.write(data)
    return "Installed"


if __name__ == "__main__":
    path = Path.home() / ".agents/skills/voicestudio/SKILL.md"
    print(f"{install(path)} at {path}")
