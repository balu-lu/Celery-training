# 📝 Exemplos de Testes - cURL e PowerShell

## 🔹 Using cURL (Command Line)

### 1. Health Check
```bash
curl http://127.0.0.1:8000/
curl http://127.0.0.1:8000/health
```

### 2. Disparar Soma
```bash
curl -X POST http://127.0.0.1:8000/calcular-soma \
  -H "Content-Type: application/json" \
  -d '{"a": 10, "b": 20}'
```

Resposta:
```json
{
  "task_id": "abc123def456ghi789jkl...",
  "status": "PENDING",
  "message": "Tarefa de soma disparada com sucesso. Calculando 10 + 20"
}
```

### 3. Disparar Fatorial
```bash
curl -X POST http://127.0.0.1:8000/calcular-fatorial \
  -H "Content-Type: application/json" \
  -d '{"numero": 5}'
```

### 4. Consultar Resultado
```bash
# Substitua ABC123DEF456GHI789JKL... pelo task_id retornado
curl http://127.0.0.1:8000/resultado/ABC123DEF456GHI789JKL...
```

---

## 🔹 PowerShell - Exemplos Completos

### Exemplo 1: Fluxo Completo de Soma

```powershell
# 1. Disparar tarefa
$body = @{
    a = 42.5
    b = 57.5
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/calcular-soma" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $body

$taskData = $response.Content | ConvertFrom-Json
$taskId = $taskData.task_id

Write-Host "Task ID: $taskId" -ForegroundColor Green

# 2. Consultar resultado (loop até sucesso)
$maxTentativas = 15
$tentativa = 1

while ($tentativa -le $maxTentativas) {
    Start-Sleep -Seconds 2
    
    $resultResponse = Invoke-WebRequest -Uri "http://127.0.0.1:8000/resultado/$taskId" `
        -Method GET
    
    $resultData = $resultResponse.Content | ConvertFrom-Json
    $status = $resultData.status
    
    Write-Host "Tentativa $tentativa - Status: $status" -ForegroundColor Yellow
    
    if ($status -eq "SUCCESS") {
        Write-Host "✓ Tarefa concluída!" -ForegroundColor Green
        Write-Host $resultData.result | ConvertTo-Json
        break
    }
    
    $tentativa++
}

if ($tentativa -gt $maxTentativas) {
    Write-Host "❌ Timeout - tarefa não foi concluída" -ForegroundColor Red
}
```

### Exemplo 2: Fluxo Completo de Fatorial

```powershell
# 1. Disparar tarefa
$body = @{
    numero = 7
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/calcular-fatorial" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $body

$taskData = $response.Content | ConvertFrom-Json
$taskId = $taskData.task_id

Write-Host "Task ID: $taskId" -ForegroundColor Green

# 2. Consultar resultado
$resultResponse = Invoke-WebRequest -Uri "http://127.0.0.1:8000/resultado/$taskId" `
    -Method GET

$resultData = $resultResponse.Content | ConvertFrom-Json

Write-Host "Status: $($resultData.status)" -ForegroundColor Yellow

if ($resultData.status -eq "SUCCESS") {
    Write-Host "Resultado: $($resultData.result.resultado)" -ForegroundColor Green
    Write-Host "Operação: $($resultData.result.operacao)" -ForegroundColor White
    Write-Host "Número: $($resultData.result.numero)!" -ForegroundColor White
}
```

### Exemplo 3: Disparar Múltiplas Tarefas

```powershell
# Array com múltiplas tarefas de soma
$tarefas = @(
    @{"a" = 10; "b" = 20},
    @{"a" = 100; "b" = 200},
    @{"a" = 5.5; "b" = 4.5}
)

$taskIds = @()

# Disparar todas as tarefas
foreach ($tarefa in $tarefas) {
    $body = $tarefa | ConvertTo-Json
    
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/calcular-soma" `
        -Method POST `
        -Headers @{"Content-Type"="application/json"} `
        -Body $body
    
    $taskData = $response.Content | ConvertFrom-Json
    $taskIds += $taskData.task_id
    
    Write-Host "Disparada: $($tarefa.a) + $($tarefa.b) - Task ID: $($taskData.task_id)" -ForegroundColor Green
}

Write-Host "`nAguardando conclusão das tarefas..." -ForegroundColor Yellow

# Consultar resultados até todas estarem prontas
$todasConcluidas = $false

while (-not $todasConcluidas) {
    Start-Sleep -Seconds 3
    
    $todasConcluidas = $true
    
    foreach ($taskId in $taskIds) {
        $resultResponse = Invoke-WebRequest -Uri "http://127.0.0.1:8000/resultado/$taskId" `
            -Method GET
        
        $resultData = $resultResponse.Content | ConvertFrom-Json
        $status = $resultData.status
        
        if ($status -ne "SUCCESS") {
            $todasConcluidas = $false
        }
        
        Write-Host "Task $taskId - Status: $status"
    }
}

Write-Host "`n✓ Todas as tarefas foram concluídas!" -ForegroundColor Green

# Exibir resultados
foreach ($taskId in $taskIds) {
    $resultResponse = Invoke-WebRequest -Uri "http://127.0.0.1:8000/resultado/$taskId" `
        -Method GET
    
    $resultData = $resultResponse.Content | ConvertFrom-Json
    
    Write-Host "$($resultData.result.a) + $($resultData.result.b) = $($resultData.result.resultado)" -ForegroundColor Cyan
}
```

### Exemplo 4: Testar Validação (Entrada Inválida)

```powershell
# Fatorial de 25 (deve ser rejeitado, máximo é 20)
$body = @{
    numero = 25
} | ConvertTo-Json

try {
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/calcular-fatorial" `
        -Method POST `
        -Headers @{"Content-Type"="application/json"} `
        -Body $body
} catch {
    Write-Host "Status: $($_.Exception.Response.StatusCode)" -ForegroundColor Yellow
    Write-Host "Erro: $($_.ErrorDetails.Message)" -ForegroundColor Red
}

# Número negativo (deve ser rejeitado)
$body = @{
    numero = -5
} | ConvertTo-Json

try {
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/calcular-fatorial" `
        -Method POST `
        -Headers @{"Content-Type"="application/json"} `
        -Body $body
} catch {
    Write-Host "Status: $($_.Exception.Response.StatusCode)" -ForegroundColor Yellow
    Write-Host "Erro: Rejeitado corretamente!" -ForegroundColor Green
}
```

---

## 🔹 Postman - Collection JSON

Importe este JSON no Postman:

```json
{
  "info": {
    "name": "Celery FastAPI API",
    "description": "Testes para API de Celery com FastAPI",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Health Check",
      "request": {
        "method": "GET",
        "url": "http://127.0.0.1:8000/"
      }
    },
    {
      "name": "Calcular Soma",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\"a\": 15, \"b\": 25}"
        },
        "url": "http://127.0.0.1:8000/calcular-soma"
      }
    },
    {
      "name": "Calcular Fatorial",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\"numero\": 7}"
        },
        "url": "http://127.0.0.1:8000/calcular-fatorial"
      }
    },
    {
      "name": "Obter Resultado",
      "request": {
        "method": "GET",
        "url": "http://127.0.0.1:8000/resultado/{{task_id}}"
      }
    }
  ]
}
```

---

## 🎯 Sequência Recomendada de Testes

1. **Health Check**
   ```powershell
   curl http://127.0.0.1:8000/health
   ```

2. **Disparar Tarefa de Soma**
   ```powershell
   curl -X POST http://127.0.0.1:8000/calcular-soma \
     -H "Content-Type: application/json" \
     -d '{"a": 10, "b": 20}'
   ```

3. **Copiar o task_id da resposta**

4. **Consultar Resultado Imediatamente** (Status: PENDING)
   ```powershell
   curl http://127.0.0.1:8000/resultado/{task_id}
   ```

5. **Aguardar 5-15 segundos**

6. **Consultar Resultado Novamente** (Status: SUCCESS com resultado)
   ```powershell
   curl http://127.0.0.1:8000/resultado/{task_id}
   ```

7. **Repetir com fatorial**

---

## 💾 Scripts Reutilizáveis

### Função PowerShell para Disparar Tarefa

```powershell
function Invoke-CeleryTask {
    param(
        [string]$Endpoint,
        [hashtable]$Params
    )
    
    $body = $Params | ConvertTo-Json
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/$Endpoint" `
        -Method POST `
        -Headers @{"Content-Type"="application/json"} `
        -Body $body
    
    return ($response.Content | ConvertFrom-Json).task_id
}

# Uso:
$taskId = Invoke-CeleryTask -Endpoint "calcular-soma" -Params @{a=10; b=20}
Write-Host "Task ID: $taskId"
```

### Função PowerShell para Consultar Resultado

```powershell
function Get-CeleryResult {
    param(
        [string]$TaskId
    )
    
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/resultado/$TaskId" `
        -Method GET
    
    return $response.Content | ConvertFrom-Json
}

# Uso:
$result = Get-CeleryResult -TaskId "abc123..."
Write-Host "Status: $($result.status)"
Write-Host "Resultado: $($result.result)"
```

---

## 📊 Esperado vs. Inesperado

### ✓ Comportamento Esperado

- API responde imediatamente com task_id
- Status inicial é "PENDING"
- Após ~5-15 segundos, status muda para "SUCCESS"
- Resultado contém os valores corretos

### ✗ Comportamento Inesperado

- API leva tempo para responder = Redis/Worker offline
- Status fica "PENDING" por muito tempo = Worker não rodando
- Erro 500 = Problema na API ou Worker
- Resultado é null = Tarefa não foi processada

---

Bom teste! 🎉
