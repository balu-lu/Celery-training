# Script para iniciar o Celery Worker
# Use: .\start-worker.ps1

Write-Host "`n╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║              INICIANDO CELERY WORKER                       ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

# Ativar venv
if (Test-Path ".\venv") {
    .\venv\Scripts\Activate.ps1
    Write-Host "✓ Ambiente virtual ativado`n" -ForegroundColor Green
} else {
    Write-Host "❌ Ambiente virtual não encontrado!" -ForegroundColor Red
    exit 1
}

# Iniciar worker
Write-Host "Iniciando Celery Worker..." -ForegroundColor Yellow
Write-Host "Pressione Ctrl+C para parar`n" -ForegroundColor Yellow

celery -A celery_app worker -l info
