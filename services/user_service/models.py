"""
Modelos do Serviço de Usuários
Implementação em POO para gerenciamento de usuários
"""

import hashlib
import secrets
from datetime import datetime
from typing import Optional, Dict, Any


class User:
    """
    Classe para representar um usuário do sistema
    Implementa Programação Orientada a Objetos
    """
    
    def __init__(self, username: str, email: str, password: str, name: str = ""):
        """
        Construtor da classe User
        
        Args:
            username (str): Nome de usuário único
            email (str): Email do usuário
            password (str): Senha em texto plano (será criptografada)
            name (str): Nome completo do usuário
        """
        self._id = self._generate_id()
        self._username = username
        self._email = email
        self._password_hash = self._hash_password(password)
        self._name = name
        self._created_at = datetime.now()
        self._is_active = True
        self._last_login = None
    
    def _generate_id(self) -> str:
        """Gera um ID único para o usuário"""
        return secrets.token_hex(16)
    
    def _hash_password(self, password: str) -> str:
        """
        Criptografa a senha usando SHA-256 com salt
        
        Args:
            password (str): Senha em texto plano
            
        Returns:
            str: Hash da senha
        """
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return f"{salt}:{password_hash}"
    
    def verify_password(self, password: str) -> bool:
        """
        Verifica se a senha fornecida está correta
        
        Args:
            password (str): Senha a ser verificada
            
        Returns:
            bool: True se a senha estiver correta
        """
        try:
            salt, stored_hash = self._password_hash.split(':')
            password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            return password_hash == stored_hash
        except ValueError:
            return False
    
    def update_last_login(self) -> None:
        """Atualiza o timestamp do último login"""
        self._last_login = datetime.now()
    
    def deactivate(self) -> None:
        """Desativa a conta do usuário"""
        self._is_active = False
    
    def activate(self) -> None:
        """Ativa a conta do usuário"""
        self._is_active = True
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Converte o usuário para dicionário (sem senha)
        
        Returns:
            Dict[str, Any]: Dados do usuário em formato dicionário
        """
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


class UserRepository:
    """
    Repositório para gerenciamento de usuários em memória
    Simula um banco de dados simples
    """
    
    def __init__(self):
        """Inicializa o repositório com lista vazia de usuários"""
        self._users: Dict[str, User] = {}
        self._username_index: Dict[str, str] = {}  # username -> user_id
        self._email_index: Dict[str, str] = {}     # email -> user_id
    
    def create_user(self, username: str, email: str, password: str, name: str = "") -> User:
        """
        Cria um novo usuário
        
        Args:
            username (str): Nome de usuário único
            email (str): Email único
            password (str): Senha
            name (str): Nome completo
            
        Returns:
            User: Usuário criado
            
        Raises:
            ValueError: Se username ou email já existirem
        """
        if self._username_index.get(username):
            raise ValueError(f"Username '{username}' já existe")
        
        if self._email_index.get(email):
            raise ValueError(f"Email '{email}' já está em uso")
        
        user = User(username, email, password, name)
        self._users[user.id] = user
        self._username_index[username] = user.id
        self._email_index[email] = user.id
        
        return user
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """
        Busca usuário por ID
        
        Args:
            user_id (str): ID do usuário
            
        Returns:
            Optional[User]: Usuário encontrado ou None
        """
        return self._users.get(user_id)
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Busca usuário por username
        
        Args:
            username (str): Username do usuário
            
        Returns:
            Optional[User]: Usuário encontrado ou None
        """
        user_id = self._username_index.get(username)
        return self._users.get(user_id) if user_id else None
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Busca usuário por email
        
        Args:
            email (str): Email do usuário
            
        Returns:
            Optional[User]: Usuário encontrado ou None
        """
        user_id = self._email_index.get(email)
        return self._users.get(user_id) if user_id else None
    
    def update_user(self, user_id: str, **kwargs) -> Optional[User]:
        """
        Atualiza dados do usuário
        
        Args:
            user_id (str): ID do usuário
            **kwargs: Dados para atualizar
            
        Returns:
            Optional[User]: Usuário atualizado ou None
        """
        user = self._users.get(user_id)
        if not user:
            return None
        
        # Atualiza campos permitidos
        if 'name' in kwargs:
            user.name = kwargs['name']
        if 'email' in kwargs:
            old_email = user.email
            user.email = kwargs['email']
            # Atualiza índices
            del self._email_index[old_email]
            self._email_index[kwargs['email']] = user_id
        
        return user
    
    def delete_user(self, user_id: str) -> bool:
        """
        Remove usuário do sistema
        
        Args:
            user_id (str): ID do usuário
            
        Returns:
            bool: True se removido com sucesso
        """
        user = self._users.get(user_id)
        if not user:
            return False
        
        # Remove dos índices
        del self._username_index[user.username]
        del self._email_index[user.email]
        del self._users[user_id]
        
        return True
    
    def list_users(self) -> list[User]:
        """
        Lista todos os usuários
        
        Returns:
            list[User]: Lista de usuários
        """
        return list(self._users.values())
    
    def get_user_count(self) -> int:
        """
        Retorna o número total de usuários
        
        Returns:
            int: Número de usuários
        """
        return len(self._users)
