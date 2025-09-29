"""
Testes Unitários - Modelos de Tarefa
Testa métodos de criação, edição e validação de tarefas
"""

import unittest
import sys
import os
from datetime import datetime, timedelta

# Adiciona o diretório raiz ao path para importar os módulos
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.task_service.models import Task, TaskRepository, TaskStatus, TaskPriority


class TestTaskModel(unittest.TestCase):
    """Testes para a classe Task"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.task = Task(
            title="Test Task",
            description="Test Description",
            user_id="user123",
            due_date=datetime.now() + timedelta(days=1),
            priority=TaskPriority.MEDIUM
        )
    
    def test_task_creation(self):
        """Testa criação de tarefa"""
        self.assertEqual(self.task.title, "Test Task")
        self.assertEqual(self.task.description, "Test Description")
        self.assertEqual(self.task.user_id, "user123")
        self.assertEqual(self.task.status, TaskStatus.PENDING)
        self.assertEqual(self.task.priority, TaskPriority.MEDIUM)
        self.assertIsNotNone(self.task.id)
        self.assertIsNotNone(self.task.created_at)
        self.assertIsNotNone(self.task.updated_at)
    
    def test_update_title(self):
        """Testa atualização do título"""
        new_title = "Updated Task Title"
        self.task.update_title(new_title)
        
        self.assertEqual(self.task.title, new_title)
        self.assertNotEqual(self.task.updated_at, self.task.created_at)
    
    def test_update_description(self):
        """Testa atualização da descrição"""
        new_description = "Updated Description"
        self.task.update_description(new_description)
        
        self.assertEqual(self.task.description, new_description)
        self.assertNotEqual(self.task.updated_at, self.task.created_at)
    
    def test_update_priority(self):
        """Testa atualização da prioridade"""
        new_priority = TaskPriority.HIGH
        self.task.update_priority(new_priority)
        
        self.assertEqual(self.task.priority, new_priority)
        self.assertNotEqual(self.task.updated_at, self.task.created_at)
    
    def test_start_task(self):
        """Testa início de tarefa"""
        # Tarefa pendente pode ser iniciada
        self.assertTrue(self.task.start_task())
        self.assertEqual(self.task.status, TaskStatus.IN_PROGRESS)
        
        # Tarefa já iniciada não pode ser iniciada novamente
        self.assertFalse(self.task.start_task())
    
    def test_complete_task(self):
        """Testa conclusão de tarefa"""
        # Tarefa pendente pode ser concluída
        self.assertTrue(self.task.complete_task())
        self.assertEqual(self.task.status, TaskStatus.COMPLETED)
        self.assertIsNotNone(self.task.completed_at)
        
        # Tarefa já concluída não pode ser concluída novamente
        self.assertFalse(self.task.complete_task())
    
    def test_cancel_task(self):
        """Testa cancelamento de tarefa"""
        # Tarefa pendente pode ser cancelada
        self.assertTrue(self.task.cancel_task())
        self.assertEqual(self.task.status, TaskStatus.CANCELLED)
        
        # Tarefa concluída não pode ser cancelada
        task2 = Task("Task 2", "Desc", "user123")
        task2.complete_task()
        self.assertFalse(task2.cancel_task())
    
    def test_add_remove_tags(self):
        """Testa adição e remoção de tags"""
        # Adiciona tags
        self.task.add_tag("work")
        self.task.add_tag("urgent")
        
        self.assertIn("work", self.task.tags)
        self.assertIn("urgent", self.task.tags)
        self.assertEqual(len(self.task.tags), 2)
        
        # Remove tag
        self.assertTrue(self.task.remove_tag("work"))
        self.assertNotIn("work", self.task.tags)
        self.assertIn("urgent", self.task.tags)
        
        # Tenta remover tag inexistente
        self.assertFalse(self.task.remove_tag("nonexistent"))
    
    def test_set_hours(self):
        """Testa definição de horas estimadas e reais"""
        # Horas estimadas
        self.task.set_estimated_hours(2.5)
        self.assertEqual(self.task.estimated_hours, 2.5)
        
        # Horas reais
        self.task.set_actual_hours(3.0)
        self.assertEqual(self.task.actual_hours, 3.0)
        
        # Valores negativos devem ser ignorados
        self.task.set_estimated_hours(-1)
        self.assertEqual(self.task.estimated_hours, 2.5)  # Não mudou
    
    def test_is_overdue(self):
        """Testa verificação de tarefa atrasada"""
        # Tarefa com prazo futuro não está atrasada
        future_date = datetime.now() + timedelta(days=1)
        self.task.update_due_date(future_date)
        self.assertFalse(self.task.is_overdue())
        
        # Tarefa com prazo passado está atrasada
        past_date = datetime.now() - timedelta(days=1)
        self.task.update_due_date(past_date)
        self.assertTrue(self.task.is_overdue())
        
        # Tarefa concluída não está atrasada mesmo com prazo passado
        self.task.complete_task()
        self.assertFalse(self.task.is_overdue())
    
    def test_days_until_due(self):
        """Testa cálculo de dias até vencimento"""
        # Tarefa sem prazo
        self.task.update_due_date(None)
        self.assertIsNone(self.task.days_until_due())
        
        # Tarefa com prazo futuro
        future_date = datetime.now() + timedelta(days=3)
        self.task.update_due_date(future_date)
        self.assertEqual(self.task.days_until_due(), 3)
        
        # Tarefa com prazo passado
        past_date = datetime.now() - timedelta(days=2)
        self.task.update_due_date(past_date)
        self.assertEqual(self.task.days_until_due(), -2)
    
    def test_to_dict(self):
        """Testa conversão para dicionário"""
        task_dict = self.task.to_dict()
        
        self.assertEqual(task_dict['title'], "Test Task")
        self.assertEqual(task_dict['description'], "Test Description")
        self.assertEqual(task_dict['user_id'], "user123")
        self.assertEqual(task_dict['status'], "pending")
        self.assertEqual(task_dict['priority'], "medium")
        self.assertIn('id', task_dict)
        self.assertIn('created_at', task_dict)
        self.assertIn('updated_at', task_dict)


class TestTaskRepository(unittest.TestCase):
    """Testes para a classe TaskRepository"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.repository = TaskRepository()
        self.user_id = "user123"
    
    def test_create_task(self):
        """Testa criação de tarefa no repositório"""
        task = self.repository.create_task(
            title="New Task",
            description="New Description",
            user_id=self.user_id,
            priority=TaskPriority.HIGH
        )
        
        self.assertIsInstance(task, Task)
        self.assertEqual(task.title, "New Task")
        self.assertEqual(task.user_id, self.user_id)
        self.assertEqual(self.repository.get_task_count_by_user(self.user_id)['total'], 1)
    
    def test_get_task_by_id(self):
        """Testa busca de tarefa por ID"""
        task = self.repository.create_task("Test Task", "Desc", self.user_id)
        found_task = self.repository.get_task_by_id(task.id)
        
        self.assertEqual(found_task.id, task.id)
        self.assertEqual(found_task.title, "Test Task")
    
    def test_get_tasks_by_user(self):
        """Testa busca de tarefas por usuário"""
        # Cria algumas tarefas
        self.repository.create_task("Task 1", "Desc 1", self.user_id)
        self.repository.create_task("Task 2", "Desc 2", self.user_id)
        self.repository.create_task("Task 3", "Desc 3", "other_user")
        
        # Busca tarefas do usuário
        user_tasks = self.repository.get_tasks_by_user(self.user_id)
        self.assertEqual(len(user_tasks), 2)
        
        # Filtra por status
        pending_tasks = self.repository.get_tasks_by_user(self.user_id, TaskStatus.PENDING)
        self.assertEqual(len(pending_tasks), 2)
    
    def test_update_task(self):
        """Testa atualização de tarefa"""
        task = self.repository.create_task("Original Title", "Original Desc", self.user_id)
        
        # Atualiza tarefa
        updated_task = self.repository.update_task(
            task.id,
            title="Updated Title",
            priority=TaskPriority.URGENT
        )
        
        self.assertEqual(updated_task.title, "Updated Title")
        self.assertEqual(updated_task.priority, TaskPriority.URGENT)
    
    def test_delete_task(self):
        """Testa exclusão de tarefa"""
        task = self.repository.create_task("Task to Delete", "Desc", self.user_id)
        initial_count = self.repository.get_task_count_by_user(self.user_id)['total']
        
        # Deleta tarefa
        success = self.repository.delete_task(task.id)
        self.assertTrue(success)
        self.assertEqual(self.repository.get_task_count_by_user(self.user_id)['total'], initial_count - 1)
    
    def test_get_task_count_by_user(self):
        """Testa contagem de tarefas por usuário"""
        # Cria tarefas com diferentes status
        task1 = self.repository.create_task("Task 1", "Desc", self.user_id)
        task2 = self.repository.create_task("Task 2", "Desc", self.user_id)
        task3 = self.repository.create_task("Task 3", "Desc", self.user_id)
        
        # Muda status das tarefas
        task1.start_task()
        task2.complete_task()
        task3.cancel_task()
        
        # Verifica contagem
        counts = self.repository.get_task_count_by_user(self.user_id)
        self.assertEqual(counts['total'], 3)
        self.assertEqual(counts['pending'], 0)
        self.assertEqual(counts['in_progress'], 1)
        self.assertEqual(counts['completed'], 1)
        self.assertEqual(counts['cancelled'], 1)
    
    def test_get_overdue_tasks(self):
        """Testa busca de tarefas atrasadas"""
        # Cria tarefa atrasada
        past_date = datetime.now() - timedelta(days=1)
        overdue_task = self.repository.create_task(
            "Overdue Task", "Desc", self.user_id, past_date
        )
        
        # Cria tarefa futura
        future_date = datetime.now() + timedelta(days=1)
        future_task = self.repository.create_task(
            "Future Task", "Desc", self.user_id, future_date
        )
        
        # Busca tarefas atrasadas
        overdue_tasks = self.repository.get_overdue_tasks(self.user_id)
        self.assertEqual(len(overdue_tasks), 1)
        self.assertEqual(overdue_tasks[0].id, overdue_task.id)
    
    def test_search_tasks(self):
        """Testa busca de tarefas por texto"""
        # Cria tarefas com diferentes conteúdos
        self.repository.create_task("Python Task", "Programming task", self.user_id)
        self.repository.create_task("Meeting Task", "Business meeting", self.user_id)
        self.repository.create_task("Other Task", "Different content", self.user_id)
        
        # Busca por "Python"
        python_tasks = self.repository.search_tasks("Python", self.user_id)
        self.assertEqual(len(python_tasks), 1)
        self.assertEqual(python_tasks[0].title, "Python Task")
        
        # Busca por "meeting"
        meeting_tasks = self.repository.search_tasks("meeting", self.user_id)
        self.assertEqual(len(meeting_tasks), 1)
        self.assertEqual(meeting_tasks[0].title, "Meeting Task")


if __name__ == '__main__':
    print("🧪 Executando Testes Unitários - Modelos de Tarefa")
    print("=" * 50)
    
    # Configuração para executar os testes
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Testes Unitários de Tarefa Concluídos!")
