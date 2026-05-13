# Script para executar os testes da API
# Use: .\run-tests.ps1

Write-Host "`n╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║              EXECUTANDO TESTES DA API                      ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

# Ativar venv
if (Test-Path ".\venv") {
    .\venv\Scripts\Activate.ps1
    Write-Host "✓ Ambiente virtual ativado`n" -ForegroundColor Green
} else {
    Write-Host "❌ Ambiente virtual não encontrado!" -ForegroundColor Red
    exit 1
}

# Executar testes
Write-Host "Executando testes de API..." -ForegroundColor Yellow
Write-Host ""

python test_api.py
