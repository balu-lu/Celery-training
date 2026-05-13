# Script para iniciar a API FastAPI
# Use: .\start-api.ps1

Write-Host "`n╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║              INICIANDO FASTAPI                             ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

# Ativar venv
if (Test-Path ".\venv") {
    .\venv\Scripts\Activate.ps1
    Write-Host "✓ Ambiente virtual ativado`n" -ForegroundColor Green
} else {
    Write-Host "❌ Ambiente virtual não encontrado!" -ForegroundColor Red
    exit 1
}

# Iniciar API
Write-Host "Iniciando FastAPI..." -ForegroundColor Yellow
Write-Host "Pressione Ctrl+C para parar`n" -ForegroundColor Yellow

Write-Host "Acesso disponível em:" -ForegroundColor Cyan
Write-Host "  • API:         http://127.0.0.1:8000" -ForegroundColor White
Write-Host "  • Swagger UI:  http://127.0.0.1:8000/docs" -ForegroundColor White
Write-Host "  • ReDoc:       http://127.0.0.1:8000/redoc`n" -ForegroundColor White

uvicorn main:app --reload --host 127.0.0.1 --port 8000
