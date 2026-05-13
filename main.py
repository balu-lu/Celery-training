"""
API FastAPI para disparar tarefas assíncronas do Celery
Endpoints para calcular soma e fatorial sem bloquear
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from celery.result import AsyncResult
from celery_app import app as celery_app, calcular_soma, calcular_fatorial
import json

# Criar aplicação FastAPI
app = FastAPI(
    title="Celery Task API",
    description="API para executar tarefas matemáticas de forma assíncrona usando Celery",
    version="1.0.0"
)


# Modelos Pydantic para validação de entrada
class SomaRequest(BaseModel):
    a: float = Field(..., description="Primeiro número", example=10.5)
    b: float = Field(..., description="Segundo número", example=20.3)


class FatorialRequest(BaseModel):
    numero: int = Field(..., ge=0, le=20,
                        description="Número inteiro entre 0 e 20", example=5)


class TaskResponse(BaseModel):
    task_id: str = Field(..., description="ID único da tarefa")
    status: str = Field(..., description="Status da tarefa")
    message: str = Field(..., description="Mensagem sobre a tarefa")


# ==================== ENDPOINT: Disparar tarefa de soma ====================

@app.post("/calcular-soma", response_model=TaskResponse)
async def dispara_soma(request: SomaRequest):
    """
    Dispara uma tarefa assíncrona para calcular a soma de dois números.

    A requisição retorna imediatamente com o ID da tarefa sem esperar pelo resultado.
    Use o endpoint /resultado/{task_id} para consultar o resultado.

    Args:
        request (SomaRequest): Objeto contendo os dois números (a e b)

    Returns:
        TaskResponse: Contém o ID da tarefa e status

    Exemplo:
        POST /calcular-soma
        {
            "a": 10,
            "b": 20
        }

        Response:
        {
            "task_id": "abc123...",
            "status": "PENDING",
            "message": "Tarefa de soma disparada com sucesso"
        }
    """
    try:
        # Disparar a tarefa assíncrona
        task = calcular_soma.delay(request.a, request.b)

        return {
            "task_id": task.id,
            "status": "PENDING",
            "message": f"Tarefa de soma disparada com sucesso. Calculando {request.a} + {request.b}"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erro ao disparar tarefa: {str(e)}")


# ==================== ENDPOINT: Disparar tarefa de fatorial ====================

@app.post("/calcular-fatorial", response_model=TaskResponse)
async def dispara_fatorial(request: FatorialRequest):
    """
    Dispara uma tarefa assíncrona para calcular o fatorial de um número.

    A requisição retorna imediatamente com o ID da tarefa sem esperar pelo resultado.
    Use o endpoint /resultado/{task_id} para consultar o resultado.

    Args:
        request (FatorialRequest): Objeto contendo o número inteiro (0 a 20)

    Returns:
        TaskResponse: Contém o ID da tarefa e status

    Exemplo:
        POST /calcular-fatorial
        {
            "numero": 5
        }

        Response:
        {
            "task_id": "def456...",
            "status": "PENDING",
            "message": "Tarefa de fatorial disparada com sucesso"
        }
    """
    try:
        # Disparar a tarefa assíncrona
        task = calcular_fatorial.delay(request.numero)

        return {
            "task_id": task.id,
            "status": "PENDING",
            "message": f"Tarefa de fatorial disparada com sucesso. Calculando {request.numero}!"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Erro ao disparar tarefa: {str(e)}")


# ==================== ENDPOINT: Consultar resultado da tarefa ====================

@app.get("/resultado/{task_id}")
async def obter_resultado(task_id: str):
    """
    Consulta o resultado de uma tarefa assíncrona.

    Use o task_id retornado pelos endpoints de cálculo para verificar o status
    e resultado da tarefa.

    Args:
        task_id (str): ID único da tarefa retornado ao disparar

    Returns:
        dict: Contém o status, resultado e informações da tarefa

    Status possíveis:
        - PENDING: Tarefa aguardando processamento ou em fila
        - STARTED: Tarefa iniciou o processamento
        - PROGRESS: Tarefa em progresso
        - SUCCESS: Tarefa concluída com sucesso
        - FAILURE: Tarefa falhou
        - RETRY: Tarefa sendo retentada
        - REVOKED: Tarefa foi revogada

    Exemplo:
        GET /resultado/abc123...

        Response quando PENDING:
        {
            "task_id": "abc123...",
            "status": "PENDING",
            "result": null,
            "message": "Tarefa ainda está sendo processada. Tente novamente em alguns segundos."
        }

        Response quando SUCCESS:
        {
            "task_id": "abc123...",
            "status": "SUCCESS",
            "result": {
                "operacao": "soma",
                "a": 10,
                "b": 20,
                "resultado": 30,
                "tempo_processamento": "~10 segundos"
            },
            "message": "Tarefa concluída com sucesso!"
        }
    """
    task_result = AsyncResult(task_id, app=celery_app)

    if task_result.state == 'PENDING':
        response = {
            "task_id": task_id,
            "status": task_result.state,
            "result": None,
            "message": "Tarefa ainda está sendo processada. Tente novamente em alguns segundos."
        }
    elif task_result.state == 'STARTED':
        response = {
            "task_id": task_id,
            "status": task_result.state,
            "result": None,
            "message": "Tarefa iniciou o processamento."
        }
    elif task_result.state == 'PROGRESS':
        response = {
            "task_id": task_id,
            "status": task_result.state,
            "result": task_result.info,
            "message": "Tarefa em progresso."
        }
    elif task_result.state == 'SUCCESS':
        response = {
            "task_id": task_id,
            "status": task_result.state,
            "result": task_result.result,
            "message": "Tarefa concluída com sucesso!"
        }
    elif task_result.state == 'FAILURE':
        response = {
            "task_id": task_id,
            "status": task_result.state,
            "result": str(task_result.info),
            "message": "Tarefa falhou durante o processamento."
        }
    else:
        response = {
            "task_id": task_id,
            "status": task_result.state,
            "result": task_result.info,
            "message": f"Estado desconhecido: {task_result.state}"
        }

    return response


# ==================== ENDPOINT: Listar todas as tarefas ====================

@app.get("/tarefas")
async def listar_tarefas():
    """
    Retorna informações gerais sobre o sistema de tarefas.

    Returns:
        dict: Informações do broker e configuração do Celery
    """
    return {
        "broker": "redis://localhost:6379/0",
        "backend": "redis://localhost:6379/0",
        "message": "Use os endpoints /calcular-soma e /calcular-fatorial para disparar tarefas",
        "endpoints": {
            "soma": "/calcular-soma",
            "fatorial": "/calcular-fatorial",
            "resultado": "/resultado/{task_id}"
        }
    }


# ==================== ENDPOINT: Health check ====================

@app.get("/")
async def health_check():
    """
    Verifica se a API está funcionando corretamente.

    Returns:
        dict: Status da API
    """
    return {
        "status": "online",
        "message": "API Celery Task está funcionando!",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health():
    """
    Endpoint de health check da API.

    Returns:
        dict: Status da saúde da aplicação
    """
    try:
        # Tentar conectar ao Redis
        redis_conn = celery_app.connection()
        redis_conn.connect()
        redis_conn.disconnect()
        redis_status = "online"
    except Exception as e:
        redis_status = f"offline - {str(e)}"

    return {
        "api_status": "online",
        "redis_status": redis_status,
        "celery_broker": "redis://localhost:6379/0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
