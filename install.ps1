$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw 'Command failed. See output above.' } }
if (!(Test-Path '.venv\Scripts\python.exe')) {
    if (Get-Command py -ErrorAction SilentlyContinue) { py -3 -m venv .venv; Check-Exit }
    elseif (Get-Command python -ErrorAction SilentlyContinue) { python -m venv .venv; Check-Exit }
    else { throw 'Install Python 3.11 or 3.12 from python.org, then rerun.' }
}
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt; Check-Exit
& .\.venv\Scripts\python.exe setup.py; Check-Exit
& .\.venv\Scripts\python.exe run.py; Check-Exit
