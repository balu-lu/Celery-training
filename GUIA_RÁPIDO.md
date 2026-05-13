# 🚀 Guia Rápido - Celery + Redis + FastAPI

## Começar em 3 minutos!

### ⚠️ Pré-requisitos Essenciais

Antes de começar, você DEVE ter **Redis Server rodando**!

#### Opção A: Redis via Docker (Recomendado - mais fácil)
```powershell
docker run -d -p 6379:6379 redis:latest
```

#### Opção B: Redis localmente
```powershell
redis-cli ping
# Se receber "PONG", Redis já está rodando
# Se receber erro de conexão, inicie: redis-server
```

---

## 🎯 Início Rápido (4 terminais PowerShell)

### Terminal 1: Ativar Ambiente Virtual
```powershell
cd c:\Users\taina\Projetos\Celery
.\venv\Scripts\Activate.ps1
```

### Terminal 2: Iniciar Celery Worker
```powershell
cd c:\Users\taina\Projetos\Celery
.\venv\Scripts\Activate.ps1
.\start-worker.ps1
```

Esperado ver:
```
[tasks]
  . celery_app.calcular_fatorial
  . celery_app.calcular_soma

[2026-05-13 10:30:00,000: WARNING/MainProcess] celery@HOSTNAME ready.
```

### Terminal 3: Iniciar FastAPI
```powershell
cd c:\Users\taina\Projetos\Celery
.\venv\Scripts\Activate.ps1
.\start-api.ps1
```

Esperado ver:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Terminal 4: Testar Manualmente (Opcional)

#### Opção A: Via Swagger UI (Interface Visual)
Abra no navegador:
- **http://127.0.0.1:8000/docs**

#### Opção B: Via Script de Teste
```powershell
cd c:\Users\taina\Projetos\Celery
.\venv\Scripts\Activate.ps1
.\run-tests.ps1
```

---

## 📝 Exemplos Rápidos com PowerShell

### Exemplo 1: Calcular Soma

```powershell
$body = @{
    a = 15
    b = 25
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/calcular-soma" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $body

$response.Content | ConvertFrom-Json
```

Resposta:
```json
{
  "task_id": "abc123def456...",
  "status": "PENDING",
  "message": "Tarefa de soma disparada com sucesso..."
}
```

### Exemplo 2: Consultar Resultado

```powershell
# Substitua ABC123DEF456 pelo task_id da resposta anterior
Invoke-WebRequest -Uri "http://127.0.0.1:8000/resultado/ABC123DEF456" `
    -Method GET | ConvertTo-Json
```

Resposta quando concluído:
```json
{
  "task_id": "abc123def456...",
  "status": "SUCCESS",
  "result": {
    "operacao": "soma",
    "a": 15,
    "b": 25,
    "resultado": 40,
    "tempo_processamento": "~10 segundos"
  },
  "message": "Tarefa concluída com sucesso!"
}
```

---

## 🔗 Endpoints Principais

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/` | GET | Health check da API |
| `/health` | GET | Status da API e Redis |
| `/calcular-soma` | POST | Disparar cálculo de soma |
| `/calcular-fatorial` | POST | Disparar cálculo de fatorial |
| `/resultado/{task_id}` | GET | Consultar resultado da tarefa |
| `/docs` | GET | Interface Swagger UI |
| `/redoc` | GET | Interface ReDoc |

---

## ⚠️ Soluções Rápidas de Problemas

### ❌ "Connection refused"
```powershell
# Redis não está rodando
redis-cli ping
# Inicie: redis-server
```

### ❌ "Module not found: celery_app"
```powershell
# Certifique-se de estar no diretório correto
cd c:\Users\taina\Projetos\Celery
# E que o venv está ativado
.\venv\Scripts\Activate.ps1
```

### ❌ Worker não processa tarefas
```powershell
# Verifique que TODOS os componentes estão rodando:
# 1. Redis: redis-cli ping (esperado: PONG)
# 2. Celery Worker: rodando em outro terminal
# 3. FastAPI: rodando em outro terminal
```

---

## 💡 Dicas de Desenvolvimento

### Swagger UI (Documentação Interativa)
```
http://127.0.0.1:8000/docs
```
Aqui você pode testar todos os endpoints sem escrever código!

### Ver logs do Worker em tempo real
Olhe o terminal onde o `celery -A celery_app worker` está rodando

### Usar Flower para monitoramento visual (opcional)
```powershell
pip install flower
flower -A celery_app --port=5555
# Acesse: http://127.0.0.1:5555
```

---

## 📋 Checklist de Configuração

- [ ] Redis rodando (`redis-cli ping` retorna `PONG`)
- [ ] Celery Worker rodando (vê tarefas sendo processadas)
- [ ] FastAPI rodando (acessível em `http://127.0.0.1:8000`)
- [ ] Consegue acessar `http://127.0.0.1:8000/docs`
- [ ] Consegue disparar POST `/calcular-soma`
- [ ] Consegue consultar GET `/resultado/{task_id}`
- [ ] Resultado retorna com `status: "SUCCESS"`

---

## 🎓 Próximas Etapas

1. **Explorar a Swagger UI** em http://127.0.0.1:8000/docs
2. **Ler o README.md completo** para entender os detalhes
3. **Customizar os tempos de sleep** em `celery_app.py`
4. **Instalar Flower** para monitoramento visual
5. **Escalar com múltiplos workers** para processar mais tarefas

---

## 📚 Documentação Completa

Veja **README.md** para documentação detalhada, incluindo:
- Explicação de cada componente
- Como configurar múltiplos workers
- Melhores práticas
- Referências e recursos

---

**Divirta-se! 🎉**
