# Celery + Redis + FastAPI - Exercício de Tarefas Assíncronas

## 📋 Objetivo

Este projeto demonstra como configurar e utilizar o **Celery** com **Redis** como broker para executar tarefas longas de forma assíncrona, sem bloquear a API **FastAPI**. Implementa dois cálculos matemáticos em background:
- **Soma**: Adiciona dois números com simulação de workload pesado
- **Fatorial**: Calcula o fatorial com implementação iterativa eficiente

## 📁 Estrutura do Projeto

```
Celery/
├── celery_app.py      # Configuração do Celery e definição das tarefas
├── main.py            # API FastAPI com endpoints
├── README.md          # Este arquivo
├── venv/              # Ambiente virtual Python
└── requirements.txt   # Dependências do projeto (opcional)
```

## 🔧 Instalação

### 1. Pré-requisitos

- **Python 3.8+** instalado
- **Redis Server** instalado e rodando localmente (porta 6379)

#### Para Windows:
Se Redis não está instalado, você pode:
- **Opção 1**: Usar WSL (Windows Subsystem for Linux) e instalar Redis lá
- **Opção 2**: Usar Docker:
  ```powershell
  docker run -d -p 6379:6379 redis:latest
  ```
- **Opção 3**: Instalar via Chocolatey:
  ```powershell
  choco install redis
  ```

### 2. Criar e Ativar Ambiente Virtual

```powershell
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual (Windows - PowerShell)
.\venv\Scripts\Activate.ps1

# Ativar ambiente virtual (Windows - CMD)
.\venv\Scripts\activate.bat

# Ativar ambiente virtual (Linux/Mac)
source venv/bin/activate
```

### 3. Instalar Dependências

```powershell
pip install celery redis fastapi uvicorn
```

Ou use o arquivo requirements.txt (se criado):
```powershell
pip install -r requirements.txt
```

**Dependências:**
- `celery==5.6.3` - Framework de filas de tarefas distribuídas
- `redis==7.4.0` - Cliente Python para Redis
- `fastapi==0.136.1` - Framework web moderno para APIs
- `uvicorn==0.46.0` - Servidor ASGI para FastAPI

## 🚀 Executando a Aplicação

### ⚠️ Importante: Certifique-se que o Redis está rodando!

**Verificar se Redis está rodando:**
```powershell
redis-cli ping
# Esperado: PONG
```

### Passo 1: Iniciar o Redis Server

Se instalou via Chocolatey:
```powershell
redis-server
```

Se usando Docker:
```powershell
docker run -d -p 6379:6379 redis:latest
```

### Passo 2: Iniciar o Celery Worker

Em um **novo terminal** (com o venv ativado):

```powershell
cd c:\Users\taina\Projetos\Celery
.\venv\Scripts\Activate.ps1
celery -A celery_app worker -l info
```

**Esperado:**
```
 -------------- celery@HOSTNAME v5.6.3 (dawn)
--- ***** -----
-- ******* ---- 
- *** --- * --- 
- ** ---------- [config]
- ** ---------- .broker: redis://localhost:6379/0
- ** ---------- .app: celery_app:0x...
- ** ---------- .concurrency: 8 (prefork)
- ** ---------- .events: OFF
- ** ---------- .max_retries: 2
- *** --- * --- 
- *** --- * --- 
 -------------- [queues]
                .celery: exchange:celery(direct) key:celery

[tasks]
  . celery_app.calcular_fatorial
  . celery_app.calcular_soma

[2026-05-13 10:30:00,000: WARNING/MainProcess] celery@HOSTNAME ready.
```

### Passo 3: Iniciar a API FastAPI

Em um **terceiro terminal** (com o venv ativado):

```powershell
cd c:\Users\taina\Projetos\Celery
.\venv\Scripts\Activate.ps1
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Esperado:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

## 🧪 Testando a Aplicação

### Opção 1: Usar a Interface Interativa do FastAPI (Swagger)

Abra o navegador e acesse:
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

### Opção 2: Usar cURL (PowerShell)

#### 1. Disparar uma tarefa de soma:

```powershell
$body = @{
    a = 15
    b = 25
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://127.0.0.1:8000/calcular-soma" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $body | ConvertTo-Json
```

**Resposta esperada:**
```json
{
  "task_id": "abc123def456...",
  "status": "PENDING",
  "message": "Tarefa de soma disparada com sucesso. Calculando 15 + 25"
}
```

#### 2. Disparar uma tarefa de fatorial:

```powershell
$body = @{
    numero = 7
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://127.0.0.1:8000/calcular-fatorial" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $body | ConvertTo-Json
```

**Resposta esperada:**
```json
{
  "task_id": "def456ghi789...",
  "status": "PENDING",
  "message": "Tarefa de fatorial disparada com sucesso. Calculando 7!"
}
```

#### 3. Consultar o resultado da tarefa:

```powershell
# Substituir ABC123DEF456... pelo task_id retornado acima
Invoke-WebRequest -Uri "http://127.0.0.1:8000/resultado/ABC123DEF456..." `
    -Method GET | ConvertTo-Json
```

**Resposta esperada (enquanto processando):**
```json
{
  "task_id": "abc123def456...",
  "status": "PROGRESS",
  "result": {
    "current": 50,
    "total": 100
  },
  "message": "Tarefa em progresso."
}
```

**Resposta esperada (após conclusão):**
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

### Opção 3: Usar Postman

1. Abra o Postman
2. Crie uma nova requisição **POST**
3. URL: `http://127.0.0.1:8000/calcular-soma`
4. Body (JSON):
   ```json
   {
     "a": 15,
     "b": 25
   }
   ```
5. Clique em "Send"
6. Copie o `task_id` da resposta
7. Crie uma nova requisição **GET**
8. URL: `http://127.0.0.1:8000/resultado/{task_id}`
9. Clique em "Send" várias vezes para ver o progresso

## 📊 Monitorando o Celery

### Ver tarefas em tempo real

No terminal onde o worker está rodando, você verá logs como:

```
[2026-05-13 10:30:45,123: INFO/MainProcess] Received task: celery_app.calcular_soma[abc123...]
[2026-05-13 10:30:45,234: INFO/PoolWorker-1] Task celery_app.calcular_soma[abc123...] received
[Tarefa abc123...] Iniciando cálculo de soma: 15 + 25
[2026-05-13 10:30:55,345: INFO/PoolWorker-1] Task celery_app.calcular_soma[abc123...] succeeded in 10.111s: {...}
```

### Usar Flower (Dashboard do Celery)

Para monitoramento visual, você pode instalar o Flower:

```powershell
pip install flower
flower -A celery_app --port=5555
```

Acesse http://127.0.0.1:5555 no navegador.

## 🎯 Endpoints da API

### 1. Health Check
**GET** `/`
- Retorna: Status da API

**GET** `/health`
- Retorna: Status da API e conexão com Redis

### 2. Disparar Tarefa de Soma
**POST** `/calcular-soma`
- Body:
  ```json
  {
    "a": 10.5,
    "b": 20.3
  }
  ```
- Retorna: `task_id`, `status`, mensagem

### 3. Disparar Tarefa de Fatorial
**POST** `/calcular-fatorial`
- Body:
  ```json
  {
    "numero": 5
  }
  ```
- Número deve estar entre 0 e 20
- Retorna: `task_id`, `status`, mensagem

### 4. Consultar Resultado
**GET** `/resultado/{task_id}`
- Retorna: Status, resultado (quando disponível), mensagem

### 5. Listar Informações das Tarefas
**GET** `/tarefas`
- Retorna: Informações do broker e endpoints disponíveis

## 📝 Detalhes da Implementação

### Tarefas Celery

#### calcular_soma(a, b)
- **Tempo de execução**: ~10 segundos (5s + 5s)
- **Entrada**: Dois números (float)
- **Saída**: Dicionário com operação, números, resultado
- **Simulação**: Sleep em duas fases para simular workload pesado

#### calcular_fatorial(n)
- **Tempo de execução**: ~5 segundos (3s + 2s)
- **Entrada**: Número inteiro entre 0 e 20
- **Saída**: Dicionário com operação, número, resultado
- **Implementação**: Iterativa (eficiente, sem risco de stack overflow)
- **Validação**: Rejeita números < 0 ou > 20

### Estados das Tarefas

| Estado | Significado |
|--------|-------------|
| `PENDING` | Aguardando processamento na fila |
| `STARTED` | Processamento iniciado |
| `PROGRESS` | Em progresso com informações de andamento |
| `SUCCESS` | Concluída com sucesso |
| `FAILURE` | Falhou durante execução |
| `RETRY` | Sendo retentada |
| `REVOKED` | Revogada/cancelada |

## 🔍 Solução de Problemas

### "Connection refused" (Conexão recusada)

**Problema**: Redis não está rodando
```
ConnectionError: Error -2 connecting to localhost:6379.
```

**Solução**:
```powershell
# Verificar se Redis está rodando
redis-cli ping

# Se não estiver, iniciar Redis:
redis-server
```

### "Module not found: celery_app"

**Problema**: Não está no diretório correto ou não ativou o venv
**Solução**:
```powershell
cd c:\Users\taina\Projetos\Celery
.\venv\Scripts\Activate.ps1
celery -A celery_app worker -l info
```

### Worker não processa tarefas

**Problema**: Worker não conectado ao Redis ou não ouve a fila
**Solução**:
1. Verifique se Redis está rodando
2. Reinicie o worker
3. Verifique logs do worker para erros

### API retorna erro ao conectar

**Problema**: FastAPI não consegue conectar ao Redis
**Solução**:
1. Verifique se Redis está rodando
2. Reinicie a API FastAPI

## 💡 Conceitos Importantes

### Assincronismo
Tarefas são disparadas e retornam imediatamente, sem bloquear a API. O resultado é consultado posteriormente.

### Broker (Redis)
Armazena as tarefas em fila. O Celery Worker busca tarefas do broker e as executa.

### Backend (Redis)
Armazena os resultados das tarefas. A API consulta o resultado através do backend.

### Worker
Processa as tarefas. Pode haver múltiplos workers para paralelizar.

### Task ID
Identificador único de cada tarefa. Permite rastrear e consultar resultados.

## 🎓 Exemplos de Fluxo

### Exemplo 1: Calcular Soma

```
1. Cliente faz POST /calcular-soma com {a: 10, b: 20}
   ↓
2. API dispara calcular_soma.delay(10, 20)
   ↓
3. API retorna task_id imediatamente (não bloqueia)
   ↓
4. Tarefa vai para fila no Redis
   ↓
5. Worker busca tarefa da fila
   ↓
6. Worker executa: resultado = 10 + 20 = 30 (com sleep)
   ↓
7. Worker salva resultado no Redis (backend)
   ↓
8. Cliente faz GET /resultado/{task_id}
   ↓
9. API retorna resultado: {"resultado": 30, ...}
```

### Exemplo 2: Calcular Fatorial

```
1. Cliente faz POST /calcular-fatorial com {numero: 5}
   ↓
2. API dispara calcular_fatorial.delay(5)
   ↓
3. API retorna task_id imediatamente (não bloqueia)
   ↓
4. Tarefa vai para fila no Redis
   ↓
5. Worker busca tarefa da fila
   ↓
6. Worker valida entrada (5 > 0 e 5 <= 20) ✓
   ↓
7. Worker executa: resultado = 5! = 120 (com sleep)
   ↓
8. Worker salva resultado no Redis (backend)
   ↓
9. Cliente faz GET /resultado/{task_id}
   ↓
10. API retorna resultado: {"resultado": 120, ...}
```

## 📦 Gerando requirements.txt

Para compartilhar as dependências, use:

```powershell
pip freeze > requirements.txt
```

Outros podem instalar com:
```powershell
pip install -r requirements.txt
```

## 🚢 Próximos Passos

- Adicionar autenticação aos endpoints
- Implementar retry automático de tarefas
- Usar Flower para monitoramento visual
- Escalabilidade com múltiplos workers
- Persistência de dados em banco de dados
- Implementar notificações em tempo real com WebSocket

## 📚 Referências

- [Documentação do Celery](https://docs.celeryproject.io/)
- [Documentação do Redis](https://redis.io/documentation)
- [Documentação do FastAPI](https://fastapi.tiangolo.com/)
- [Documentação do Uvicorn](https://www.uvicorn.org/)

---

**Desenvolvido para fins educacionais** 📚
