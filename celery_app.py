"""
Configuração do Celery com Redis como broker
Define as tarefas assíncronas para cálculos matemáticos
"""

import time
import math
from celery import Celery

# Configurar o Celery com Redis como broker
app = Celery(
    'celery_app',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/0'
)

# Configuração adicional do Celery
app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutos
)


@app.task(bind=True)
def calcular_soma(self, a, b):
    """
    Tarefa assíncrona para calcular a soma de dois números
    
    Args:
        a (float): Primeiro número
        b (float): Segundo número
        
    Returns:
        dict: Dicionário contendo os números, resultado e informações da tarefa
    """
    try:
        # Simular operação demorada
        print(f"[Tarefa {self.request.id}] Iniciando cálculo de soma: {a} + {b}")
        
        # Atualizar o estado da tarefa
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100})
        
        # Simular workload pesado
        time.sleep(5)
        
        # Atualizar progresso
        self.update_state(state='PROGRESS', meta={'current': 50, 'total': 100})
        time.sleep(5)
        
        resultado = a + b
        
        print(f"[Tarefa {self.request.id}] Cálculo concluído: {a} + {b} = {resultado}")
        
        return {
            'operacao': 'soma',
            'a': a,
            'b': b,
            'resultado': resultado,
            'tempo_processamento': '~10 segundos'
        }
    
    except Exception as e:
        print(f"[Tarefa {self.request.id}] Erro na tarefa: {str(e)}")
        raise


@app.task(bind=True)
def calcular_fatorial(self, n):
    """
    Tarefa assíncrona para calcular o fatorial de um número
    Implementação iterativa para evitar estouro de pilha
    
    Args:
        n (int): Número inteiro não-negativo
        
    Returns:
        dict: Dicionário contendo o número, resultado e informações da tarefa
        
    Raises:
        ValueError: Se n for negativo ou não for um inteiro
    """
    try:
        # Validar entrada
        if not isinstance(n, int) or n < 0:
            raise ValueError("O número deve ser um inteiro não-negativo")
        
        # Limite razoável para fatorial (evitar números muito grandes)
        if n > 20:
            raise ValueError("O número deve ser menor ou igual a 20 para evitar números muito grandes")
        
        print(f"[Tarefa {self.request.id}] Iniciando cálculo de fatorial: {n}!")
        
        # Atualizar o estado da tarefa
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100})
        
        # Simular workload pesado
        time.sleep(3)
        
        # Calcular fatorial de forma iterativa (eficiente)
        resultado = 1
        for i in range(2, n + 1):
            resultado *= i
        
        self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100})
        
        # Simular mais processamento
        time.sleep(2)
        
        print(f"[Tarefa {self.request.id}] Cálculo concluído: {n}! = {resultado}")
        
        return {
            'operacao': 'fatorial',
            'numero': n,
            'resultado': resultado,
            'tempo_processamento': '~5 segundos'
        }
    
    except ValueError as e:
        print(f"[Tarefa {self.request.id}] Erro de validação: {str(e)}")
        raise
    except Exception as e:
        print(f"[Tarefa {self.request.id}] Erro na tarefa: {str(e)}")
        raise


if __name__ == '__main__':
    app.start()
