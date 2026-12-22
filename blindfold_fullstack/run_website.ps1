# Start Blindfold Full-Stack Website
$backendDir = Join-Path $PSScriptRoot "backend"
Set-Location $backendDir

Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "       Starting Blindfold Full-Stack Website" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

$pythonExe = $null
if (Get-Command python -ErrorAction SilentlyContinue) {
    try {
        $test = & python -c "import fastapi, uvicorn; print('ok')" 2>$null
        if ($test -match "ok") { $pythonExe = "python" }
    } catch {}
}

if (-not $pythonExe -and (Test-Path "C:\Program Files\LibreOffice\program\python.exe")) {
    $pythonExe = "C:\Program Files\LibreOffice\program\python.exe"
}

if (-not $pythonExe) {
    Write-Error "Python with fastapi and uvicorn was not found."
    exit 1
}

Write-Host "[INFO] Starting server on http://localhost:8000 using $pythonExe" -ForegroundColor Green
& $pythonExe -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
