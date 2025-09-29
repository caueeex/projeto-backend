"""
Modelos do Serviço de Tarefas
Implementação em POO para gerenciamento de tarefas
"""

import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from enum import Enum


class TaskStatus(Enum):
    """Enum para status das tarefas"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """Enum para prioridades das tarefas"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Task:
    """
    Classe para representar uma tarefa do sistema
    Implementa Programação Orientada a Objetos
    """
    
    def __init__(self, title: str, description: str, user_id: str, 
                 due_date: Optional[datetime] = None, priority: TaskPriority = TaskPriority.MEDIUM):
        """
        Construtor da classe Task
        
        Args:
            title (str): Título da tarefa
            description (str): Descrição da tarefa
            user_id (str): ID do usuário proprietário
            due_date (Optional[datetime]): Data de vencimento
            priority (TaskPriority): Prioridade da tarefa
        """
        self._id = self._generate_id()
        self._title = title
        self._description = description
        self._user_id = user_id
        self._status = TaskStatus.PENDING
        self._priority = priority
        self._due_date = due_date
        self._created_at = datetime.now()
        self._updated_at = datetime.now()
        self._completed_at = None
        self._tags = []
        self._estimated_hours = None
        self._actual_hours = None
    
    def _generate_id(self) -> str:
        """Gera um ID único para a tarefa"""
        return secrets.token_hex(16)
    
    def update_title(self, new_title: str) -> None:
        """
        Atualiza o título da tarefa
        
        Args:
            new_title (str): Novo título
        """
        if new_title and new_title.strip():
            self._title = new_title.strip()
            self._updated_at = datetime.now()
    
    def update_description(self, new_description: str) -> None:
        """
        Atualiza a descrição da tarefa
        
        Args:
            new_description (str): Nova descrição
        """
        self._description = new_description
        self._updated_at = datetime.now()
    
    def update_priority(self, new_priority: TaskPriority) -> None:
        """
        Atualiza a prioridade da tarefa
        
        Args:
            new_priority (TaskPriority): Nova prioridade
        """
        self._priority = new_priority
        self._updated_at = datetime.now()
    
    def update_due_date(self, new_due_date: Optional[datetime]) -> None:
        """
        Atualiza a data de vencimento
        
        Args:
            new_due_date (Optional[datetime]): Nova data de vencimento
        """
        self._due_date = new_due_date
        self._updated_at = datetime.now()
    
    def start_task(self) -> bool:
        """
        Inicia a tarefa (muda status para IN_PROGRESS)
        
        Returns:
            bool: True se iniciada com sucesso
        """
        if self._status == TaskStatus.PENDING:
            self._status = TaskStatus.IN_PROGRESS
            self._updated_at = datetime.now()
            return True
        return False
    
    def complete_task(self) -> bool:
        """
        Completa a tarefa (muda status para COMPLETED)
        
        Returns:
            bool: True se completada com sucesso
        """
        if self._status in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]:
            self._status = TaskStatus.COMPLETED
            self._completed_at = datetime.now()
            self._updated_at = datetime.now()
            return True
        return False
    
    def cancel_task(self) -> bool:
        """
        Cancela a tarefa (muda status para CANCELLED)
        
        Returns:
            bool: True se cancelada com sucesso
        """
        if self._status != TaskStatus.COMPLETED:
            self._status = TaskStatus.CANCELLED
            self._updated_at = datetime.now()
            return True
        return False
    
    def add_tag(self, tag: str) -> None:
        """
        Adiciona uma tag à tarefa
        
        Args:
            tag (str): Tag a ser adicionada
        """
        if tag and tag.strip() and tag not in self._tags:
            self._tags.append(tag.strip())
            self._updated_at = datetime.now()
    
    def remove_tag(self, tag: str) -> bool:
        """
        Remove uma tag da tarefa
        
        Args:
            tag (str): Tag a ser removida
            
        Returns:
            bool: True se removida com sucesso
        """
        if tag in self._tags:
            self._tags.remove(tag)
            self._updated_at = datetime.now()
            return True
        return False
    
    def set_estimated_hours(self, hours: float) -> None:
        """
        Define horas estimadas para a tarefa
        
        Args:
            hours (float): Horas estimadas
        """
        if hours >= 0:
            self._estimated_hours = hours
            self._updated_at = datetime.now()
    
    def set_actual_hours(self, hours: float) -> None:
        """
        Define horas reais gastas na tarefa
        
        Args:
            hours (float): Horas reais
        """
        if hours >= 0:
            self._actual_hours = hours
            self._updated_at = datetime.now()
    
    def is_overdue(self) -> bool:
        """
        Verifica se a tarefa está atrasada
        
        Returns:
            bool: True se estiver atrasada
        """
        if self._due_date and self._status not in [TaskStatus.COMPLETED, TaskStatus.CANCELLED]:
            return datetime.now() > self._due_date
        return False
    
    def days_until_due(self) -> Optional[int]:
        """
        Calcula dias até o vencimento
        
        Returns:
            Optional[int]: Dias até vencimento ou None se não houver data
        """
        if self._due_date:
            delta = self._due_date - datetime.now()
            return delta.days
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Converte a tarefa para dicionário
        
        Returns:
            Dict[str, Any]: Dados da tarefa em formato dicionário
        """
        return {
            'id': self._id,
            'title': self._title,
            'description': self._description,
            'user_id': self._user_id,
            'status': self._status.value,
            'priority': self._priority.value,
            'due_date': self._due_date.isoformat() if self._due_date else None,
            'created_at': self._created_at.isoformat(),
            'updated_at': self._updated_at.isoformat(),
            'completed_at': self._completed_at.isoformat() if self._completed_at else None,
            'tags': self._tags,
            'estimated_hours': self._estimated_hours,
            'actual_hours': self._actual_hours,
            'is_overdue': self.is_overdue(),
            'days_until_due': self.days_until_due()
        }
    
    # Getters
    @property
    def id(self) -> str:
        return self._id
    
    @property
    def title(self) -> str:
        return self._title
    
    @property
    def description(self) -> str:
        return self._description
    
    @property
    def user_id(self) -> str:
        return self._user_id
    
    @property
    def status(self) -> TaskStatus:
        return self._status
    
    @property
    def priority(self) -> TaskPriority:
        return self._priority
    
    @property
    def due_date(self) -> Optional[datetime]:
        return self._due_date
    
    @property
    def created_at(self) -> datetime:
        return self._created_at
    
    @property
    def updated_at(self) -> datetime:
        return self._updated_at
    
    @property
    def completed_at(self) -> Optional[datetime]:
        return self._completed_at
    
    @property
    def tags(self) -> List[str]:
        return self._tags.copy()
    
    @property
    def estimated_hours(self) -> Optional[float]:
        return self._estimated_hours
    
    @property
    def actual_hours(self) -> Optional[float]:
        return self._actual_hours


class TaskRepository:
    """
    Repositório para gerenciamento de tarefas em memória
    Simula um banco de dados simples
    """
    
    def __init__(self):
        """Inicializa o repositório com lista vazia de tarefas"""
        self._tasks: Dict[str, Task] = {}
        self._user_tasks: Dict[str, List[str]] = {}  # user_id -> list of task_ids
    
    def create_task(self, title: str, description: str, user_id: str,
                   due_date: Optional[datetime] = None, priority: TaskPriority = TaskPriority.MEDIUM) -> Task:
        """
        Cria uma nova tarefa
        
        Args:
            title (str): Título da tarefa
            description (str): Descrição da tarefa
            user_id (str): ID do usuário proprietário
            due_date (Optional[datetime]): Data de vencimento
            priority (TaskPriority): Prioridade da tarefa
            
        Returns:
            Task: Tarefa criada
        """
        task = Task(title, description, user_id, due_date, priority)
        self._tasks[task.id] = task
        
        # Adiciona à lista de tarefas do usuário
        if user_id not in self._user_tasks:
            self._user_tasks[user_id] = []
        self._user_tasks[user_id].append(task.id)
        
        return task
    
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """
        Busca tarefa por ID
        
        Args:
            task_id (str): ID da tarefa
            
        Returns:
            Optional[Task]: Tarefa encontrada ou None
        """
        return self._tasks.get(task_id)
    
    def get_tasks_by_user(self, user_id: str, status: Optional[TaskStatus] = None) -> List[Task]:
        """
        Busca tarefas de um usuário
        
        Args:
            user_id (str): ID do usuário
            status (Optional[TaskStatus]): Filtrar por status
            
        Returns:
            List[Task]: Lista de tarefas do usuário
        """
        task_ids = self._user_tasks.get(user_id, [])
        tasks = [self._tasks[task_id] for task_id in task_ids if task_id in self._tasks]
        
        if status:
            tasks = [task for task in tasks if task.status == status]
        
        return tasks
    
    def get_all_tasks(self, status: Optional[TaskStatus] = None) -> List[Task]:
        """
        Busca todas as tarefas
        
        Args:
            status (Optional[TaskStatus]): Filtrar por status
            
        Returns:
            List[Task]: Lista de todas as tarefas
        """
        tasks = list(self._tasks.values())
        
        if status:
            tasks = [task for task in tasks if task.status == status]
        
        return tasks
    
    def update_task(self, task_id: str, **kwargs) -> Optional[Task]:
        """
        Atualiza dados da tarefa
        
        Args:
            task_id (str): ID da tarefa
            **kwargs: Dados para atualizar
            
        Returns:
            Optional[Task]: Tarefa atualizada ou None
        """
        task = self._tasks.get(task_id)
        if not task:
            return None
        
        # Atualiza campos permitidos
        if 'title' in kwargs:
            task.update_title(kwargs['title'])
        if 'description' in kwargs:
            task.update_description(kwargs['description'])
        if 'priority' in kwargs:
            task.update_priority(kwargs['priority'])
        if 'due_date' in kwargs:
            task.update_due_date(kwargs['due_date'])
        if 'estimated_hours' in kwargs:
            task.set_estimated_hours(kwargs['estimated_hours'])
        if 'actual_hours' in kwargs:
            task.set_actual_hours(kwargs['actual_hours'])
        
        return task
    
    def delete_task(self, task_id: str) -> bool:
        """
        Remove tarefa do sistema
        
        Args:
            task_id (str): ID da tarefa
            
        Returns:
            bool: True se removida com sucesso
        """
        task = self._tasks.get(task_id)
        if not task:
            return False
        
        # Remove da lista de tarefas do usuário
        user_id = task.user_id
        if user_id in self._user_tasks and task_id in self._user_tasks[user_id]:
            self._user_tasks[user_id].remove(task_id)
        
        # Remove da lista principal
        del self._tasks[task_id]
        
        return True
    
    def get_task_count_by_user(self, user_id: str) -> Dict[str, int]:
        """
        Conta tarefas por status para um usuário
        
        Args:
            user_id (str): ID do usuário
            
        Returns:
            Dict[str, int]: Contagem por status
        """
        tasks = self.get_tasks_by_user(user_id)
        counts = {
            'total': len(tasks),
            'pending': 0,
            'in_progress': 0,
            'completed': 0,
            'cancelled': 0
        }
        
        for task in tasks:
            counts[task.status.value] += 1
        
        return counts
    
    def get_overdue_tasks(self, user_id: Optional[str] = None) -> List[Task]:
        """
        Busca tarefas atrasadas
        
        Args:
            user_id (Optional[str]): Filtrar por usuário
            
        Returns:
            List[Task]: Lista de tarefas atrasadas
        """
        if user_id:
            tasks = self.get_tasks_by_user(user_id)
        else:
            tasks = self.get_all_tasks()
        
        return [task for task in tasks if task.is_overdue()]
    
    def search_tasks(self, query: str, user_id: Optional[str] = None) -> List[Task]:
        """
        Busca tarefas por texto
        
        Args:
            query (str): Texto de busca
            user_id (Optional[str]): Filtrar por usuário
            
        Returns:
            List[Task]: Lista de tarefas encontradas
        """
        if user_id:
            tasks = self.get_tasks_by_user(user_id)
        else:
            tasks = self.get_all_tasks()
        
        query_lower = query.lower()
        results = []
        
        for task in tasks:
            if (query_lower in task.title.lower() or 
                query_lower in task.description.lower() or
                any(query_lower in tag.lower() for tag in task.tags)):
                results.append(task)
        
        return results
