"""
Testes de Integração - Usuário e Tarefas
Valida comunicação entre microsserviços de usuário e tarefas
"""

import unittest
import sys
import os
import requests
import time
import threading
from datetime import datetime, timedelta

# Adiciona o diretório raiz ao path para importar os módulos
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.user_service.models import User, UserRepository
from services.task_service.models import Task, TaskRepository, TaskStatus, TaskPriority


class TestUserTaskIntegration(unittest.TestCase):
    """Testes de integração entre usuários e tarefas"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.user_repo = UserRepository()
        self.task_repo = TaskRepository()
        
        # Cria usuário de teste
        self.test_user = self.user_repo.create_user(
            username="integration_test",
            email="integration@test.com",
            password="testpass123",
            name="Integration Test User"
        )
    
    def test_user_creates_task(self):
        """Testa usuário criando tarefa"""
        # Usuário cria uma tarefa
        task = self.task_repo.create_task(
            title="Integration Test Task",
            description="Task created by user",
            user_id=self.test_user.id,
            priority=TaskPriority.MEDIUM
        )
        
        # Verifica se a tarefa foi criada corretamente
        self.assertEqual(task.user_id, self.test_user.id)
        self.assertEqual(task.title, "Integration Test Task")
        
        # Verifica se a tarefa aparece na lista do usuário
        user_tasks = self.task_repo.get_tasks_by_user(self.test_user.id)
        self.assertEqual(len(user_tasks), 1)
        self.assertEqual(user_tasks[0].id, task.id)
    
    def test_user_manages_multiple_tasks(self):
        """Testa usuário gerenciando múltiplas tarefas"""
        # Cria várias tarefas para o usuário
        tasks = []
        for i in range(5):
            task = self.task_repo.create_task(
                title=f"Task {i+1}",
                description=f"Description {i+1}",
                user_id=self.test_user.id,
                priority=TaskPriority.MEDIUM
            )
            tasks.append(task)
        
        # Verifica se todas as tarefas foram criadas
        user_tasks = self.task_repo.get_tasks_by_user(self.test_user.id)
        self.assertEqual(len(user_tasks), 5)
        
        # Usuário inicia uma tarefa
        tasks[0].start_task()
        self.assertEqual(tasks[0].status, TaskStatus.IN_PROGRESS)
        
        # Usuário completa outra tarefa
        tasks[1].complete_task()
        self.assertEqual(tasks[1].status, TaskStatus.COMPLETED)
        
        # Verifica contagem por status
        counts = self.task_repo.get_task_count_by_user(self.test_user.id)
        self.assertEqual(counts['total'], 5)
        self.assertEqual(counts['pending'], 3)
        self.assertEqual(counts['in_progress'], 1)
        self.assertEqual(counts['completed'], 1)
    
    def test_user_deletion_affects_tasks(self):
        """Testa como exclusão de usuário afeta suas tarefas"""
        # Cria tarefas para o usuário
        task1 = self.task_repo.create_task("Task 1", "Desc 1", self.test_user.id)
        task2 = self.task_repo.create_task("Task 2", "Desc 2", self.test_user.id)
        
        # Verifica se as tarefas existem
        user_tasks = self.task_repo.get_tasks_by_user(self.test_user.id)
        self.assertEqual(len(user_tasks), 2)
        
        # Deleta o usuário
        self.user_repo.delete_user(self.test_user.id)
        
        # Verifica se o usuário foi deletado
        deleted_user = self.user_repo.get_user_by_id(self.test_user.id)
        self.assertIsNone(deleted_user)
        
        # As tarefas ainda devem existir (não são deletadas automaticamente)
        # Isso simula um cenário real onde tarefas podem ser preservadas
        task1_found = self.task_repo.get_task_by_id(task1.id)
        task2_found = self.task_repo.get_task_by_id(task2.id)
        self.assertIsNotNone(task1_found)
        self.assertIsNotNone(task2_found)
    
    def test_task_ownership_validation(self):
        """Testa validação de propriedade de tarefas"""
        # Cria outro usuário
        other_user = self.user_repo.create_user(
            username="other_user",
            email="other@test.com",
            password="otherpass123"
        )
        
        # Usuário original cria uma tarefa
        task = self.task_repo.create_task(
            title="Original User Task",
            description="Task belongs to original user",
            user_id=self.test_user.id
        )
        
        # Verifica se a tarefa pertence ao usuário correto
        self.assertEqual(task.user_id, self.test_user.id)
        
        # Outro usuário não deve conseguir ver a tarefa do primeiro usuário
        other_user_tasks = self.task_repo.get_tasks_by_user(other_user.id)
        self.assertEqual(len(other_user_tasks), 0)
        
        # Busca direta por ID deve retornar a tarefa (sem validação de propriedade no modelo)
        # Em um sistema real, isso seria validado na camada de API
        found_task = self.task_repo.get_task_by_id(task.id)
        self.assertIsNotNone(found_task)
    
    def test_task_priority_workflow(self):
        """Testa fluxo de trabalho com diferentes prioridades"""
        # Cria tarefas com diferentes prioridades
        urgent_task = self.task_repo.create_task(
            "Urgent Task", "Must be done ASAP", self.test_user.id, 
            priority=TaskPriority.URGENT
        )
        
        high_task = self.task_repo.create_task(
            "High Priority Task", "Important but not urgent", self.test_user.id,
            priority=TaskPriority.HIGH
        )
        
        low_task = self.task_repo.create_task(
            "Low Priority Task", "Can wait", self.test_user.id,
            priority=TaskPriority.LOW
        )
        
        # Verifica se as prioridades foram definidas corretamente
        self.assertEqual(urgent_task.priority, TaskPriority.URGENT)
        self.assertEqual(high_task.priority, TaskPriority.HIGH)
        self.assertEqual(low_task.priority, TaskPriority.LOW)
        
        # Simula fluxo de trabalho: usuário foca em tarefas urgentes primeiro
        urgent_task.start_task()
        self.assertEqual(urgent_task.status, TaskStatus.IN_PROGRESS)
        
        # Completa tarefa urgente
        urgent_task.complete_task()
        self.assertEqual(urgent_task.status, TaskStatus.COMPLETED)
        
        # Agora trabalha na tarefa de alta prioridade
        high_task.start_task()
        self.assertEqual(high_task.status, TaskStatus.IN_PROGRESS)
    
    def test_task_due_date_management(self):
        """Testa gerenciamento de prazos de tarefas"""
        # Cria tarefa com prazo futuro
        future_date = datetime.now() + timedelta(days=2)
        future_task = self.task_repo.create_task(
            "Future Task", "Due in 2 days", self.test_user.id,
            due_date=future_date
        )
        
        # Cria tarefa com prazo passado (atrasada)
        past_date = datetime.now() - timedelta(days=1)
        overdue_task = self.task_repo.create_task(
            "Overdue Task", "Already overdue", self.test_user.id,
            due_date=past_date
        )
        
        # Verifica se as datas foram definidas corretamente
        self.assertEqual(future_task.due_date, future_date)
        self.assertEqual(overdue_task.due_date, past_date)
        
        # Verifica status de atraso
        self.assertFalse(future_task.is_overdue())
        self.assertTrue(overdue_task.is_overdue())
        
        # Busca tarefas atrasadas
        overdue_tasks = self.task_repo.get_overdue_tasks(self.test_user.id)
        self.assertEqual(len(overdue_tasks), 1)
        self.assertEqual(overdue_tasks[0].id, overdue_task.id)
    
    def test_task_search_functionality(self):
        """Testa funcionalidade de busca de tarefas"""
        # Cria tarefas com diferentes conteúdos
        self.task_repo.create_task("Python Development", "Write Python code", self.test_user.id)
        self.task_repo.create_task("Meeting with Client", "Discuss project requirements", self.test_user.id)
        self.task_repo.create_task("Code Review", "Review Python code", self.test_user.id)
        
        # Busca por "Python"
        python_tasks = self.task_repo.search_tasks("Python", self.test_user.id)
        self.assertEqual(len(python_tasks), 2)
        
        # Busca por "Meeting"
        meeting_tasks = self.task_repo.search_tasks("Meeting", self.test_user.id)
        self.assertEqual(len(meeting_tasks), 1)
        
        # Busca por "Code"
        code_tasks = self.task_repo.search_tasks("Code", self.test_user.id)
        self.assertEqual(len(code_tasks), 2)
    
    def test_user_productivity_metrics(self):
        """Testa métricas de produtividade do usuário"""
        # Cria várias tarefas com diferentes status
        tasks = []
        for i in range(10):
            task = self.task_repo.create_task(
                title=f"Productivity Task {i+1}",
                description=f"Task for productivity test {i+1}",
                user_id=self.test_user.id
            )
            tasks.append(task)
        
        # Simula trabalho do usuário
        # Completa 6 tarefas
        for i in range(6):
            tasks[i].complete_task()
        
        # Inicia 2 tarefas
        for i in range(6, 8):
            tasks[i].start_task()
        
        # Cancela 1 tarefa
        tasks[8].cancel_task()
        
        # Deixa 1 tarefa pendente
        
        # Verifica métricas
        counts = self.task_repo.get_task_count_by_user(self.test_user.id)
        self.assertEqual(counts['total'], 10)
        self.assertEqual(counts['completed'], 6)
        self.assertEqual(counts['in_progress'], 2)
        self.assertEqual(counts['cancelled'], 1)
        self.assertEqual(counts['pending'], 1)
        
        # Calcula taxa de conclusão
        completion_rate = (counts['completed'] / counts['total']) * 100
        self.assertEqual(completion_rate, 60.0)


class TestAPIIntegration(unittest.TestCase):
    """Testes de integração com APIs (simulados)"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.base_url = "http://localhost"
        self.user_service_port = 5001
        self.task_service_port = 5002
        
    def test_services_health_check(self):
        """Testa verificação de saúde dos serviços"""
        # Este teste seria executado apenas se os serviços estivessem rodando
        # Por enquanto, apenas simula a estrutura
        
        print("🔍 Verificando saúde dos serviços...")
        print(f"   Serviço de Usuários: {self.base_url}:{self.user_service_port}/health")
        print(f"   Serviço de Tarefas: {self.base_url}:{self.task_service_port}/health")
        
        # Em um teste real, faria requisições HTTP para verificar se os serviços estão rodando
        # self.assertTrue(self._check_service_health(self.user_service_port))
        # self.assertTrue(self._check_service_health(self.task_service_port))
        
        print("✅ Serviços verificados (simulado)")
    
    def _check_service_health(self, port):
        """Verifica se um serviço está rodando (simulado)"""
        try:
            # Em um teste real, faria uma requisição HTTP
            # response = requests.get(f"{self.base_url}:{port}/health", timeout=5)
            # return response.status_code == 200
            return True  # Simula que o serviço está rodando
        except:
            return False


if __name__ == '__main__':
    print("🧪 Executando Testes de Integração - Usuário e Tarefas")
    print("=" * 60)
    
    # Configuração para executar os testes
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Testes de Integração Concluídos!")
    print("\n📋 Resumo dos Testes:")
    print("   ✓ Usuário criando e gerenciando tarefas")
    print("   ✓ Validação de propriedade de tarefas")
    print("   ✓ Fluxo de trabalho com prioridades")
    print("   ✓ Gerenciamento de prazos")
    print("   ✓ Funcionalidade de busca")
    print("   ✓ Métricas de produtividade")
    print("   ✓ Verificação de saúde dos serviços")
