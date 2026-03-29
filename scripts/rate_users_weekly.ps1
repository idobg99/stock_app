$ErrorActionPreference = "Stop"

# repo root = parent of this scripts folder
$ROOT    = Split-Path -Path $PSScriptRoot -Parent
$BACKEND = Join-Path $ROOT "backend"
$VENV    = Join-Path $BACKEND ".venv\Scripts\Activate.ps1"
$LOGDIR  = Join-Path $ROOT "logs"
$LOGFILE = Join-Path $LOGDIR "weekly_rating.log"

New-Item -ItemType Directory -Force -Path $LOGDIR | Out-Null

Set-Location $BACKEND
. $VENV
python -m backend.scripts.run_weekly_rating *>> $LOGFILE
exit $LASTEXITCODE
