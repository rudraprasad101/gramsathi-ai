<#
.SYNOPSIS
    Starts the GramSathi environment with native Ollama.
#>

$ErrorActionPreference = "Stop"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "   GramSathi Environment Setup           " -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan

# Determine docker compose command
$composeCmd = "docker-compose"
try {
    docker compose version >$null 2>&1
    if ($LASTEXITCODE -eq 0) { $composeCmd = "docker compose" }
} catch {}

Write-Host "Launching Ollama and Docker Services in a new window..." -ForegroundColor Yellow

# Launch Windows Terminal with two tabs:
# Tab 1: ollama serve
# Tab 2: docker compose up --build
wt -w -1 new-tab -d . cmd /k "set OLLAMA_HOST=0.0.0.0 && ollama serve" `; new-tab -d . powershell -NoExit -Command "$composeCmd up --build"

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  Environment launched!                  " -ForegroundColor Green
Write-Host "  Frontend: http://localhost:3000        "
Write-Host "  Backend:  http://localhost:8000        "
Write-Host "=========================================" -ForegroundColor Cyan
