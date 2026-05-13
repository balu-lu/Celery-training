"""
Script para testar os endpoints da API Celery + FastAPI
Execute este script para testar automaticamente todos os endpoints
"""

import requests
import time
import json
from typing import Dict, Any

# URL base da API
BASE_URL = "http://127.0.0.1:8000"

# Cores para output colorido (Windows PowerShell)


class Cores:
    VERDE = "\033[92m"
    VERMELHO = "\033[91m"
    AMARELO = "\033[93m"
    AZUL = "\033[94m"
    RESET = "\033[0m"
    NEGRITO = "\033[1m"


def print_titulo(titulo: str):
    """Imprime um título formatado"""
    print(f"\n{Cores.NEGRITO}{Cores.AZUL}{'='*60}")
    print(f"  {titulo}")
    print(f"{'='*60}{Cores.RESET}\n")


def print_sucesso(mensagem: str):
    """Imprime mensagem de sucesso"""
    print(f"{Cores.VERDE}✓ {mensagem}{Cores.RESET}")


def print_erro(mensagem: str):
    """Imprime mensagem de erro"""
    print(f"{Cores.VERMELHO}✗ {mensagem}{Cores.RESET}")


def print_aviso(mensagem: str):
    """Imprime mensagem de aviso"""
    print(f"{Cores.AMARELO}⚠ {mensagem}{Cores.RESET}")


def print_info(titulo: str, conteudo: Dict[Any, Any]):
    """Imprime informações formatadas"""
    print(f"{Cores.NEGRITO}{titulo}:{Cores.RESET}")
    print(json.dumps(conteudo, indent=2, ensure_ascii=False))


def testar_health_check():
    """Teste 1: Health Check"""
    print_titulo("TESTE 1: Health Check")

    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print_sucesso("API está online")
            print_info("Resposta", response.json())
            return True
        else:
            print_erro(f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print_erro(f"Erro ao conectar com a API: {str(e)}")
        print_aviso(
            "Certifique-se de que a API FastAPI está rodando em http://127.0.0.1:8000")
        return False


def testar_health_redis():
    """Teste 2: Health Check com status do Redis"""
    print_titulo("TESTE 2: Health Check (Redis)")

    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            dados = response.json()
            print_sucesso("Health check retornou com sucesso")
            print_info("Resposta", dados)

            if "offline" in str(dados.get("redis_status", "")):
                print_aviso(
                    "Redis parece estar offline - verifique se Redis Server está rodando")
                return False
            return True
        else:
            print_erro(f"Status code: {response.status_code}")
            return False
    except Exception as e:
        print_erro(f"Erro: {str(e)}")
        return False


def testar_calcular_soma():
    """Teste 3: Disparar tarefa de soma"""
    print_titulo("TESTE 3: Disparar Tarefa de Soma")

    try:
        payload = {"a": 15.5, "b": 24.5}
        print(f"Enviando: {payload}")

        response = requests.post(
            f"{BASE_URL}/calcular-soma",
            json=payload,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            dados = response.json()
            print_sucesso("Tarefa de soma disparada com sucesso")
            print_info("Resposta", dados)
            return dados.get("task_id")
        else:
            print_erro(f"Status code: {response.status_code}")
            print_info("Erro", response.json())
            return None
    except Exception as e:
        print_erro(f"Erro: {str(e)}")
        return None


def testar_calcular_fatorial():
    """Teste 4: Disparar tarefa de fatorial"""
    print_titulo("TESTE 4: Disparar Tarefa de Fatorial")

    try:
        payload = {"numero": 7}
        print(f"Enviando: {payload}")

        response = requests.post(
            f"{BASE_URL}/calcular-fatorial",
            json=payload,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            dados = response.json()
            print_sucesso("Tarefa de fatorial disparada com sucesso")
            print_info("Resposta", dados)
            return dados.get("task_id")
        else:
            print_erro(f"Status code: {response.status_code}")
            print_info("Erro", response.json())
            return None
    except Exception as e:
        print_erro(f"Erro: {str(e)}")
        return None


def consultar_resultado(task_id: str, tentativas: int = 10, intervalo: int = 2):
    """Consulta o resultado de uma tarefa com retry"""
    print(f"\nConsultando resultado da tarefa: {task_id}")
    print(f"Tentativas: {tentativas}, Intervalo: {intervalo}s\n")

    for tentativa in range(1, tentativas + 1):
        try:
            response = requests.get(f"{BASE_URL}/resultado/{task_id}")

            if response.status_code == 200:
                dados = response.json()
                status = dados.get("status")

                print(f"[Tentativa {tentativa}/{tentativas}] Status: {status}")

                if status == "SUCCESS":
                    print_sucesso(f"Tarefa concluída com sucesso!")
                    print_info("Resultado", dados)
                    return True
                elif status in ["PENDING", "STARTED", "PROGRESS"]:
                    print_aviso(f"Tarefa ainda processando...")
                    if tentativa < tentativas:
                        print(
                            f"Aguardando {intervalo} segundos antes da próxima consulta...\n")
                        time.sleep(intervalo)
                else:
                    print_info("Status da Tarefa", dados)
            else:
                print_erro(f"Erro HTTP: {response.status_code}")
        except Exception as e:
            print_erro(f"Erro ao consultar resultado: {str(e)}")

    print_aviso("Tarefa ainda não foi concluída após todas as tentativas")
    print("Você pode continuar consultando o resultado usando:")
    print(f"GET {BASE_URL}/resultado/{task_id}")
    return False


def testar_entrada_invalida():
    """Teste 5: Testar validação de entrada"""
    print_titulo("TESTE 5: Validação de Entrada (Fatorial inválido)")

    try:
        payload = {"numero": 25}  # > 20, deve rejeitar
        print(f"Enviando fatorial inválido: {payload}")

        response = requests.post(
            f"{BASE_URL}/calcular-fatorial",
            json=payload,
            headers={"Content-Type": "application/json"}
        )

        # Unprocessable Entity (validação falhou)
        if response.status_code == 422:
            print_sucesso(
                "Validação funcionou corretamente - entrada rejeitada")
            print_info("Resposta", response.json())
        else:
            print(f"Status code: {response.status_code}")
            print_info("Resposta", response.json())
    except Exception as e:
        print_erro(f"Erro: {str(e)}")


def testar_listar_tarefas():
    """Teste 6: Listar informações das tarefas"""
    print_titulo("TESTE 6: Listar Informações das Tarefas")

    try:
        response = requests.get(f"{BASE_URL}/tarefas")

        if response.status_code == 200:
            print_sucesso("Informações das tarefas obtidas com sucesso")
            print_info("Resposta", response.json())
        else:
            print_erro(f"Status code: {response.status_code}")
    except Exception as e:
        print_erro(f"Erro: {str(e)}")


def main():
    """Função principal para executar todos os testes"""

    print(f"\n{Cores.NEGRITO}{Cores.AZUL}")
    print("╔" + "═"*58 + "╗")
    print("║" + " "*15 + "TESTE DE API - CELERY + FASTAPI" + " "*11 + "║")
    print("╚" + "═"*58 + "╝")
    print(f"{Cores.RESET}")

    # Teste 1: Health Check básico
    if not testar_health_check():
        print_erro("\n❌ Falha crítica: API não está respondendo")
        print_aviso("Inicie a API com: uvicorn main:app --reload")
        return

    # Teste 2: Health Check com Redis
    if not testar_health_redis():
        print_aviso("\n⚠️  Redis pode estar offline")
        print_aviso("Inicie o Redis com: redis-server")

    # Teste 3: Disparar soma
    task_id_soma = testar_calcular_soma()

    # Teste 4: Disparar fatorial
    task_id_fatorial = testar_calcular_fatorial()

    # Teste 5: Validação
    testar_entrada_invalida()

    # Teste 6: Listar tarefas
    testar_listar_tarefas()

    # Consultar resultados
    if task_id_soma:
        print_titulo("CONSULTANDO RESULTADO - SOMA")
        consultar_resultado(task_id_soma, tentativas=15, intervalo=1)

    if task_id_fatorial:
        print_titulo("CONSULTANDO RESULTADO - FATORIAL")
        consultar_resultado(task_id_fatorial, tentativas=15, intervalo=1)

    # Resumo final
    print_titulo("RESUMO DOS TESTES")
    print(f"{Cores.VERDE}✓ Testes completados!{Cores.RESET}")
    print("\nObrigado por usar o teste automático da API!")
    print(f"\nDocumentação da API disponível em: {BASE_URL}/docs")


if __name__ == "__main__":
    main()
