"""Install a pinned Genie-Voice client or launch the verified local copy."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
REVISION = "1683e3a7ba4bc721e6222e828c578d180199a79f"
CLIENT = ROOT / ".venv-voice" / "clients" / REVISION
DIGESTS = {
    "genie_voice.py": "bacee08621e794c6f50e8bc444248c5524c395eab09cca5423570599f2943c3b",
    "mic_level.ps1": "71fbf4eb3c0935f5b2d58186ebcaed7f36a58f11b31e78d5ebeac64e0943b6a5",
    "voice_logic.py": "74c3236e362b91fd08bca77261b55810b869bf933da32ec80f43c494a16a4604",
    "voice_timer.py": "d436d3e80c396853adff1e7c65ff7e34f79be4c690a20bfa76570ecc133e0247",
    "requirements.txt": "f396c086d22fcc7fdc6c9dde3cf0b7211b33357f8a308df76981bc7491ae1d57",
    "LICENSE": "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
    "NOTICE": "6e9aaeebd2a70f83321cd1110de959671939d4889c272ad7309e84b8247aebfe"
}


def verify(folder):
    for name, expected in DIGESTS.items():
        path = folder / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Missing or changed Genie-Voice file: {name}. Check your installation.")


def install():
    if not CLIENT.exists():
        CLIENT.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=CLIENT.parent) as tmp:
            stage = Path(tmp) / "client"
            stage.mkdir()
            for name in DIGESTS:
                url = f"https://raw.githubusercontent.com/rajasekhar2790/Genie-Voice/{REVISION}/{name}"
                with urlopen(url, timeout=30) as response:
                    (stage / name).write_bytes(response.read(250000))
            verify(stage)
            stage.rename(CLIENT)
    verify(CLIENT)
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(CLIENT / "requirements.txt")], check=True)


def main(args):
    if args == ["--install-client"]:
        install()
        return 0
    if not CLIENT.exists():
        raise SystemExit("Run scripts/setup_voice_windows.ps1 once to install Genie-Voice.")
    verify(CLIENT)
    return subprocess.call([sys.executable, str(CLIENT / "genie_voice.py"), "--env", str(ROOT / ".env"), *args])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
