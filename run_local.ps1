<#
.SYNOPSIS
    Runs GramSathi locally WITHOUT Docker.
    Uses SQLite + in-memory cache — no external services needed.
    
.USAGE
    .\run_local.ps1
#>

$ErrorActionPreference = "Stop"
$BackendDir = Join-Path $PSScriptRoot "gramsathi_backend"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "   GramSathi Local Dev (No Docker)       " -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan

# ── Detect Python ──────────────────────────────────────────────────────────
$PythonCmd = "python"
try {
    & python --version 2>&1 | Out-Null
} catch {
    $PythonCmd = "python3"
}

Write-Host "`n[1/4] Running database migrations..." -ForegroundColor Yellow
& $PythonCmd "$BackendDir\manage.py" migrate --run-syncdb
if ($LASTEXITCODE -ne 0) { Write-Host "Migration failed!" -ForegroundColor Red; exit 1 }

Write-Host "`n[2/4] Setting up admin user and default schemes..." -ForegroundColor Yellow
& $PythonCmd "$BackendDir\manage.py" setup_admin
if ($LASTEXITCODE -ne 0) { Write-Host "Setup admin failed!" -ForegroundColor Red; exit 1 }

Write-Host "`n[3/4] Starting Django development server on port 8000..." -ForegroundColor Yellow
Write-Host "      Backend API: http://localhost:8000/api/" -ForegroundColor Green
Write-Host "      Admin Panel: http://localhost:8000/admin/" -ForegroundColor Green

# ── Open frontend in browser ───────────────────────────────────────────────
Write-Host "`n[4/4] Opening frontend in your browser..." -ForegroundColor Yellow
$FrontendPath = Join-Path $PSScriptRoot "gramsathi_frontend\index.html"
Start-Process $FrontendPath

Write-Host "`n=========================================" -ForegroundColor Cyan
Write-Host "   Admin credentials: admin / admin123   " -ForegroundColor Green
Write-Host "   Press Ctrl+C to stop the server       " -ForegroundColor Yellow
Write-Host "=========================================`n" -ForegroundColor Cyan

# Run Django in the current window (blocking)
& $PythonCmd "$BackendDir\manage.py" runserver 0.0.0.0:8000
