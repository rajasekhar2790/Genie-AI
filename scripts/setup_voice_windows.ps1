param(
  [switch]$FixMicLevel,
  [switch]$WarmModel
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root
if (-not (Test-Path ".env")) { throw "Genie .env not found. Run scripts/setup.sh or upgrade your existing install first." }
if (-not (Get-Command py -ErrorAction SilentlyContinue) -and -not (Get-Command python -ErrorAction SilentlyContinue)) {
  throw "Python 3.11-3.13 is required on Windows."
}
$Python = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
if (-not (Test-Path ".venv-voice")) { & $Python -m venv .venv-voice }
& .\.venv-voice\Scripts\python.exe -m pip install --upgrade pip
& .\.venv-voice\Scripts\python.exe -m pip install -r desktop_voice\requirements.txt
if ($FixMicLevel) { powershell -NoProfile -ExecutionPolicy Bypass -File desktop_voice\mic_level.ps1 }
if ($WarmModel) {
  $Model = "tiny.en"
  $envLine = Get-Content .env | Where-Object { $_ -match '^GENIE_VOICE_STT_MODEL=' } | Select-Object -First 1
  if ($envLine) { $Model = ($envLine -split '=',2)[1].Trim() }
  & .\.venv-voice\Scripts\python.exe -c "from faster_whisper import WhisperModel; WhisperModel('$Model', device='cpu', compute_type='int8'); print('Voice model ready: $Model')"
}
Write-Host "Voice companion installed."
Write-Host "List microphones: .\.venv-voice\Scripts\python.exe desktop_voice\genie_voice.py --list-mics"
Write-Host "Start:            .\.venv-voice\Scripts\python.exe desktop_voice\genie_voice.py"
Write-Host "Health:           .\.venv-voice\Scripts\python.exe desktop_voice\genie_voice.py --health"
