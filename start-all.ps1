# Script para iniciar todos os componentes do projeto Celery
# Use: .\start-all.ps1

Write-Host "`n╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║        INICIANDO APLICAÇÃO CELERY + FASTAPI + REDIS        ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

# Verificar se estamos no diretório correto
if (-not (Test-Path ".\celery_app.py")) {
    Write-Host "❌ Erro: celery_app.py não encontrado!" -ForegroundColor Red
    Write-Host "Execute este script no diretório raiz do projeto (c:\Users\taina\Projetos\Celery)" -ForegroundColor Yellow
    exit 1
}

# Verificar se venv existe
if (-not (Test-Path ".\venv")) {
    Write-Host "❌ Erro: Ambiente virtual não encontrado!" -ForegroundColor Red
    Write-Host "Crie o ambiente virtual com: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

# Ativar venv
Write-Host "1️⃣  Ativando ambiente virtual..." -ForegroundColor Green
.\venv\Scripts\Activate.ps1

Write-Host "`n✓ Ambiente virtual ativado" -ForegroundColor Green
Write-Host "`nOs próximos passos devem ser executados em terminais separados:
" -ForegroundColor Yellow

Write-Host "2️⃣  REDIS SERVER (em um novo terminal PowerShell):" -ForegroundColor Cyan
Write-Host "    redis-server`n" -ForegroundColor White

Write-Host "3️⃣  CELERY WORKER (em um outro terminal PowerShell):" -ForegroundColor Cyan
Write-Host "    cd c:\Users\taina\Projetos\Celery" -ForegroundColor White
Write-Host "    .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "    celery -A celery_app worker -l info`n" -ForegroundColor White

Write-Host "4️⃣  FASTAPI (em um outro terminal PowerShell):" -ForegroundColor Cyan
Write-Host "    cd c:\Users\taina\Projetos\Celery" -ForegroundColor White
Write-Host "    .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "    uvicorn main:app --reload --host 127.0.0.1 --port 8000`n" -ForegroundColor White

Write-Host "5️⃣  TESTAR A API (em outro terminal, opcional):" -ForegroundColor Cyan
Write-Host "    cd c:\Users\taina\Projetos\Celery" -ForegroundColor White
Write-Host "    .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "    python test_api.py`n" -ForegroundColor White

Write-Host "DICAS:" -ForegroundColor Yellow
Write-Host "  • Swagger UI:      http://127.0.0.1:8000/docs" -ForegroundColor White
Write-Host "  • ReDoc:           http://127.0.0.1:8000/redoc" -ForegroundColor White
Write-Host "  • Health Check:    http://127.0.0.1:8000/health" -ForegroundColor White
Write-Host "  • Flower (opcional): pip install flower && flower -A celery_app" -ForegroundColor White

Write-Host "`n⚠️  Pressione Ctrl+C em qualquer terminal para parar o serviço" -ForegroundColor Yellow
