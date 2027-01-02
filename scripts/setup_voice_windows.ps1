param([switch]$FixMicLevel, [switch]$WarmModel)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
if (-not (Test-Path ".env")) { throw "Run scripts/setup.sh first to generate the Genie .env file." }
$Python = ".\.venv-voice\Scripts\python.exe"
if (-not (Test-Path $Python)) {
  if (Get-Command py -ErrorAction SilentlyContinue) { py -3.12 -m venv .venv-voice }
  else { python -m venv .venv-voice }
  if ($LASTEXITCODE -ne 0) { throw "Install Python 3.12 for Windows." }
}
& $Python .\desktop_voice\genie_voice.py --install-client
if ($LASTEXITCODE -ne 0) { throw "Genie-Voice installation failed." }
if ($WarmModel) {
  $Model = "tiny.en"
  $Line = Get-Content .env | Where-Object { $_ -match '^GENIE_VOICE_STT_MODEL=' } | Select-Object -First 1
  if ($Line) { $Model = ($Line -split '=',2)[1].Trim() }
  & $Python -c "import sys; from faster_whisper import WhisperModel; WhisperModel(sys.argv[1], device='cpu', compute_type='int8')" $Model
  if ($LASTEXITCODE -ne 0) { throw "Voice model setup failed." }
}
if ($FixMicLevel) {
  & $Python .\desktop_voice\genie_voice.py --fix-mic-level --health
  if ($LASTEXITCODE -ne 0) { throw "Microphone setup failed." }
}
Write-Host "Start Genie Voice with $Python .\desktop_voice\genie_voice.py"
