"""
Modelos com Banco de Dados MySQL
Integração com phpMyAdmin do XAMPP
"""

import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from enum import Enum
from database import db_manager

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

class User:
    """Classe para representar um usuário com persistência em MySQL"""
    
    def __init__(self, username: str, email: str, password: str, name: str = "", 
                 user_id: str = None, created_at: datetime = None, 
                 is_active: bool = True, last_login: datetime = None):
        self._id = user_id or self._generate_id()
        self._username = username
        self._email = email
        self._password_hash = self._hash_password(password) if password else ""
        self._name = name
        self._created_at = created_at or datetime.now()
        self._is_active = is_active
        self._last_login = last_login
    
    def _generate_id(self) -> str:
        """Gera um ID único para o usuário"""
        return secrets.token_hex(16)
    
    def _hash_password(self, password: str) -> str:
        """Criptografa a senha usando SHA-256 com salt"""
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return f"{salt}:{password_hash}"
    
    def verify_password(self, password: str) -> bool:
        """Verifica se a senha fornecida está correta"""
        try:
            salt, stored_hash = self._password_hash.split(':')
            password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            return password_hash == stored_hash
        except ValueError:
            return False
    
    def save(self) -> bool:
        """Salva o usuário no banco de dados"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    INSERT INTO users (id, username, email, password_hash, name, created_at, is_active, last_login)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    username = VALUES(username),
                    email = VALUES(email),
                    password_hash = VALUES(password_hash),
                    name = VALUES(name),
                    is_active = VALUES(is_active),
                    last_login = VALUES(last_login)
                """, (
                    self._id, self._username, self._email, self._password_hash,
                    self._name, self._created_at, self._is_active, self._last_login
                ))
                return True
        except Exception as e:
            print(f"Erro ao salvar usuário: {e}")
            return False
    
    def update(self) -> bool:
        """Atualiza o usuário no banco de dados"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    UPDATE users SET
                    username = %s, email = %s, password_hash = %s, name = %s,
                    is_active = %s, last_login = %s
                    WHERE id = %s
                """, (
                    self._username, self._email, self._password_hash, self._name,
                    self._is_active, self._last_login, self._id
                ))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao atualizar usuário: {e}")
            return False
    
    def delete(self) -> bool:
        """Remove o usuário do banco de dados"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("DELETE FROM users WHERE id = %s", (self._id,))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao deletar usuário: {e}")
            return False
    
    @classmethod
    def get_by_id(cls, user_id: str) -> Optional['User']:
        """Busca usuário por ID"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM users WHERE id = %s
                """, (user_id,))
                row = cursor.fetchone()
                if row:
                    return cls(
                        username=row['username'],
                        email=row['email'],
                        password="",  # Não retorna senha
                        name=row['name'],
                        user_id=row['id'],
                        created_at=row['created_at'],
                        is_active=bool(row['is_active']),
                        last_login=row['last_login']
                    )
                return None
        except Exception as e:
            print(f"Erro ao buscar usuário por ID: {e}")
            return None
    
    @classmethod
    def get_by_username(cls, username: str) -> Optional['User']:
        """Busca usuário por username"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM users WHERE username = %s
                """, (username,))
                row = cursor.fetchone()
                if row:
                    return cls(
                        username=row['username'],
                        email=row['email'],
                        password="",  # Não retorna senha
                        name=row['name'],
                        user_id=row['id'],
                        created_at=row['created_at'],
                        is_active=bool(row['is_active']),
                        last_login=row['last_login']
                    )
                return None
        except Exception as e:
            print(f"Erro ao buscar usuário por username: {e}")
            return None
    
    @classmethod
    def get_by_email(cls, email: str) -> Optional['User']:
        """Busca usuário por email"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM users WHERE email = %s
                """, (email,))
                row = cursor.fetchone()
                if row:
                    return cls(
                        username=row['username'],
                        email=row['email'],
                        password="",  # Não retorna senha
                        name=row['name'],
                        user_id=row['id'],
                        created_at=row['created_at'],
                        is_active=bool(row['is_active']),
                        last_login=row['last_login']
                    )
                return None
        except Exception as e:
            print(f"Erro ao buscar usuário por email: {e}")
            return None
    
    @classmethod
    def get_all(cls) -> List['User']:
        """Lista todos os usuários"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM users ORDER BY created_at DESC
                """)
                rows = cursor.fetchall()
                users = []
                for row in rows:
                    users.append(cls(
                        username=row['username'],
                        email=row['email'],
                        password="",  # Não retorna senha
                        name=row['name'],
                        user_id=row['id'],
                        created_at=row['created_at'],
                        is_active=bool(row['is_active']),
                        last_login=row['last_login']
                    ))
                return users
        except Exception as e:
            print(f"Erro ao listar usuários: {e}")
            return []
    
    def update_last_login(self) -> None:
        """Atualiza o timestamp do último login"""
        self._last_login = datetime.now()
        self.update()
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte o usuário para dicionário"""
        return {
            'id': self._id,
            'username': self._username,
            'email': self._email,
            'name': self._name,
            'created_at': self._created_at.isoformat(),
            'is_active': self._is_active,
            'last_login': self._last_login.isoformat() if self._last_login else None
        }
    
    # Getters
    @property
    def id(self) -> str:
        return self._id
    
    @property
    def username(self) -> str:
        return self._username
    
    @property
    def email(self) -> str:
        return self._email
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def created_at(self) -> datetime:
        return self._created_at
    
    @property
    def is_active(self) -> bool:
        return self._is_active
    
    @property
    def last_login(self) -> Optional[datetime]:
        return self._last_login
    
    # Setters
    @name.setter
    def name(self, value: str) -> None:
        self._name = value
    
    @email.setter
    def email(self, value: str) -> None:
        self._email = value

class Task:
    """Classe para representar uma tarefa com persistência em MySQL"""
    
    def __init__(self, title: str, description: str, user_id: str, 
                 due_date: Optional[datetime] = None, priority: TaskPriority = TaskPriority.MEDIUM,
                 task_id: str = None, status: TaskStatus = TaskStatus.PENDING,
                 created_at: datetime = None, updated_at: datetime = None,
                 completed_at: datetime = None, estimated_hours: float = None,
                 actual_hours: float = None):
        self._id = task_id or self._generate_id()
        self._title = title
        self._description = description
        self._user_id = user_id
        self._status = status
        self._priority = priority
        self._due_date = due_date
        self._created_at = created_at or datetime.now()
        self._updated_at = updated_at or datetime.now()
        self._completed_at = completed_at
        self._estimated_hours = estimated_hours
        self._actual_hours = actual_hours
        self._tags = []
    
    def _generate_id(self) -> str:
        """Gera um ID único para a tarefa"""
        return secrets.token_hex(16)
    
    def save(self) -> bool:
        """Salva a tarefa no banco de dados"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    INSERT INTO tasks (id, title, description, user_id, status, priority,
                                    due_date, created_at, updated_at, completed_at,
                                    estimated_hours, actual_hours)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    title = VALUES(title),
                    description = VALUES(description),
                    status = VALUES(status),
                    priority = VALUES(priority),
                    due_date = VALUES(due_date),
                    updated_at = VALUES(updated_at),
                    completed_at = VALUES(completed_at),
                    estimated_hours = VALUES(estimated_hours),
                    actual_hours = VALUES(actual_hours)
                """, (
                    self._id, self._title, self._description, self._user_id,
                    self._status.value, self._priority.value, self._due_date,
                    self._created_at, self._updated_at, self._completed_at,
                    self._estimated_hours, self._actual_hours
                ))
                return True
        except Exception as e:
            print(f"Erro ao salvar tarefa: {e}")
            return False
    
    def update(self) -> bool:
        """Atualiza a tarefa no banco de dados"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    UPDATE tasks SET
                    title = %s, description = %s, status = %s, priority = %s,
                    due_date = %s, updated_at = %s, completed_at = %s,
                    estimated_hours = %s, actual_hours = %s
                    WHERE id = %s
                """, (
                    self._title, self._description, self._status.value, self._priority.value,
                    self._due_date, self._updated_at, self._completed_at,
                    self._estimated_hours, self._actual_hours, self._id
                ))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao atualizar tarefa: {e}")
            return False
    
    def delete(self) -> bool:
        """Remove a tarefa do banco de dados"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("DELETE FROM tasks WHERE id = %s", (self._id,))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Erro ao deletar tarefa: {e}")
            return False
    
    @classmethod
    def get_by_id(cls, task_id: str) -> Optional['Task']:
        """Busca tarefa por ID"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM tasks WHERE id = %s
                """, (task_id,))
                row = cursor.fetchone()
                if row:
                    return cls._from_row(row)
                return None
        except Exception as e:
            print(f"Erro ao buscar tarefa por ID: {e}")
            return None
    
    @classmethod
    def get_by_user(cls, user_id: str, status: Optional[TaskStatus] = None) -> List['Task']:
        """Busca tarefas de um usuário"""
        try:
            with db_manager.get_cursor() as cursor:
                if status:
                    cursor.execute("""
                        SELECT * FROM tasks WHERE user_id = %s AND status = %s
                        ORDER BY created_at DESC
                    """, (user_id, status.value))
                else:
                    cursor.execute("""
                        SELECT * FROM tasks WHERE user_id = %s
                        ORDER BY created_at DESC
                    """, (user_id,))
                
                rows = cursor.fetchall()
                tasks = []
                for row in rows:
                    task = cls._from_row(row)
                    task._load_tags()
                    tasks.append(task)
                return tasks
        except Exception as e:
            print(f"Erro ao buscar tarefas do usuário: {e}")
            return []
    
    @classmethod
    def _from_row(cls, row: Dict[str, Any]) -> 'Task':
        """Cria instância de Task a partir de uma linha do banco"""
        return cls(
            title=row['title'],
            description=row['description'],
            user_id=row['user_id'],
            due_date=row['due_date'],
            priority=TaskPriority(row['priority']),
            task_id=row['id'],
            status=TaskStatus(row['status']),
            created_at=row['created_at'],
            updated_at=row['updated_at'],
            completed_at=row['completed_at'],
            estimated_hours=float(row['estimated_hours']) if row['estimated_hours'] else None,
            actual_hours=float(row['actual_hours']) if row['actual_hours'] else None
        )
    
    def _load_tags(self):
        """Carrega tags da tarefa do banco"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    SELECT tag FROM task_tags WHERE task_id = %s
                """, (self._id,))
                rows = cursor.fetchall()
                self._tags = [row['tag'] for row in rows]
        except Exception as e:
            print(f"Erro ao carregar tags: {e}")
            self._tags = []
    
    def add_tag(self, tag: str) -> bool:
        """Adiciona uma tag à tarefa"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    INSERT IGNORE INTO task_tags (task_id, tag) VALUES (%s, %s)
                """, (self._id, tag))
                if cursor.rowcount > 0:
                    self._tags.append(tag)
                    return True
                return False
        except Exception as e:
            print(f"Erro ao adicionar tag: {e}")
            return False
    
    def remove_tag(self, tag: str) -> bool:
        """Remove uma tag da tarefa"""
        try:
            with db_manager.get_cursor() as cursor:
                cursor.execute("""
                    DELETE FROM task_tags WHERE task_id = %s AND tag = %s
                """, (self._id, tag))
                if cursor.rowcount > 0:
                    self._tags.remove(tag)
                    return True
                return False
        except Exception as e:
            print(f"Erro ao remover tag: {e}")
            return False
    
    def start_task(self) -> bool:
        """Inicia a tarefa"""
        if self._status == TaskStatus.PENDING:
            self._status = TaskStatus.IN_PROGRESS
            self._updated_at = datetime.now()
            return self.update()
        return False
    
    def complete_task(self) -> bool:
        """Completa a tarefa"""
        if self._status in [TaskStatus.PENDING, TaskStatus.IN_PROGRESS]:
            self._status = TaskStatus.COMPLETED
            self._completed_at = datetime.now()
            self._updated_at = datetime.now()
            return self.update()
        return False
    
    def cancel_task(self) -> bool:
        """Cancela a tarefa"""
        if self._status != TaskStatus.COMPLETED:
            self._status = TaskStatus.CANCELLED
            self._updated_at = datetime.now()
            return self.update()
        return False
    
    def is_overdue(self) -> bool:
        """Verifica se a tarefa está atrasada"""
        if self._due_date and self._status not in [TaskStatus.COMPLETED, TaskStatus.CANCELLED]:
            return datetime.now() > self._due_date
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte a tarefa para dicionário"""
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
            'is_overdue': self.is_overdue()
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

