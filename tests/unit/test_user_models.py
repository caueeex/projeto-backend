"""
Testes Unitários - Modelos de Usuário
Testa métodos de criação, edição e validação de usuários
"""

import unittest
import sys
import os
from datetime import datetime

# Adiciona o diretório raiz ao path para importar os módulos
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.user_service.models import User, UserRepository


class TestUserModel(unittest.TestCase):
    """Testes para a classe User"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.user = User(
            username="testuser",
            email="test@example.com",
            password="password123",
            name="Test User"
        )
    
    def test_user_creation(self):
        """Testa criação de usuário"""
        self.assertEqual(self.user.username, "testuser")
        self.assertEqual(self.user.email, "test@example.com")
        self.assertEqual(self.user.name, "Test User")
        self.assertTrue(self.user.is_active)
        self.assertIsNotNone(self.user.id)
        self.assertIsNotNone(self.user.created_at)
    
    def test_password_hashing(self):
        """Testa criptografia de senha"""
        # Verifica se a senha foi criptografada
        self.assertNotEqual(self.user._password_hash, "password123")
        self.assertIn(":", self.user._password_hash)  # Formato salt:hash
    
    def test_password_verification(self):
        """Testa verificação de senha"""
        # Senha correta
        self.assertTrue(self.user.verify_password("password123"))
        # Senha incorreta
        self.assertFalse(self.user.verify_password("wrongpassword"))
        self.assertFalse(self.user.verify_password(""))
    
    def test_update_last_login(self):
        """Testa atualização do último login"""
        initial_login = self.user.last_login
        self.user.update_last_login()
        self.assertNotEqual(self.user.last_login, initial_login)
        self.assertIsNotNone(self.user.last_login)
    
    def test_user_activation_deactivation(self):
        """Testa ativação e desativação de usuário"""
        # Desativar
        self.user.deactivate()
        self.assertFalse(self.user.is_active)
        
        # Ativar
        self.user.activate()
        self.assertTrue(self.user.is_active)
    
    def test_to_dict(self):
        """Testa conversão para dicionário"""
        user_dict = self.user.to_dict()
        
        self.assertEqual(user_dict['username'], "testuser")
        self.assertEqual(user_dict['email'], "test@example.com")
        self.assertEqual(user_dict['name'], "Test User")
        self.assertTrue(user_dict['is_active'])
        self.assertIn('id', user_dict)
        self.assertIn('created_at', user_dict)
        # Senha não deve estar no dicionário
        self.assertNotIn('password', user_dict)
        self.assertNotIn('_password_hash', user_dict)


class TestUserRepository(unittest.TestCase):
    """Testes para a classe UserRepository"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.repository = UserRepository()
    
    def test_create_user(self):
        """Testa criação de usuário no repositório"""
        user = self.repository.create_user(
            username="newuser",
            email="new@example.com",
            password="password123",
            name="New User"
        )
        
        self.assertIsInstance(user, User)
        self.assertEqual(user.username, "newuser")
        self.assertEqual(self.repository.get_user_count(), 1)
    
    def test_duplicate_username(self):
        """Testa tentativa de criar usuário com username duplicado"""
        # Cria primeiro usuário
        self.repository.create_user("duplicate", "first@example.com", "pass123")
        
        # Tenta criar segundo usuário com mesmo username
        with self.assertRaises(ValueError) as context:
            self.repository.create_user("duplicate", "second@example.com", "pass123")
        
        self.assertIn("Username 'duplicate' já existe", str(context.exception))
    
    def test_duplicate_email(self):
        """Testa tentativa de criar usuário com email duplicado"""
        # Cria primeiro usuário
        self.repository.create_user("user1", "duplicate@example.com", "pass123")
        
        # Tenta criar segundo usuário com mesmo email
        with self.assertRaises(ValueError) as context:
            self.repository.create_user("user2", "duplicate@example.com", "pass123")
        
        self.assertIn("Email 'duplicate@example.com' já está em uso", str(context.exception))
    
    def test_get_user_by_id(self):
        """Testa busca de usuário por ID"""
        user = self.repository.create_user("testuser", "test@example.com", "pass123")
        found_user = self.repository.get_user_by_id(user.id)
        
        self.assertEqual(found_user.id, user.id)
        self.assertEqual(found_user.username, "testuser")
    
    def test_get_user_by_username(self):
        """Testa busca de usuário por username"""
        user = self.repository.create_user("testuser", "test@example.com", "pass123")
        found_user = self.repository.get_user_by_username("testuser")
        
        self.assertEqual(found_user.id, user.id)
        self.assertEqual(found_user.username, "testuser")
    
    def test_get_user_by_email(self):
        """Testa busca de usuário por email"""
        user = self.repository.create_user("testuser", "test@example.com", "pass123")
        found_user = self.repository.get_user_by_email("test@example.com")
        
        self.assertEqual(found_user.id, user.id)
        self.assertEqual(found_user.email, "test@example.com")
    
    def test_update_user(self):
        """Testa atualização de usuário"""
        user = self.repository.create_user("testuser", "test@example.com", "pass123")
        
        # Atualiza nome e email
        updated_user = self.repository.update_user(
            user.id,
            name="Updated Name",
            email="updated@example.com"
        )
        
        self.assertEqual(updated_user.name, "Updated Name")
        self.assertEqual(updated_user.email, "updated@example.com")
    
    def test_delete_user(self):
        """Testa exclusão de usuário"""
        user = self.repository.create_user("testuser", "test@example.com", "pass123")
        initial_count = self.repository.get_user_count()
        
        # Deleta usuário
        success = self.repository.delete_user(user.id)
        self.assertTrue(success)
        self.assertEqual(self.repository.get_user_count(), initial_count - 1)
        
        # Tenta buscar usuário deletado
        deleted_user = self.repository.get_user_by_id(user.id)
        self.assertIsNone(deleted_user)
    
    def test_list_users(self):
        """Testa listagem de usuários"""
        # Cria alguns usuários
        self.repository.create_user("user1", "user1@example.com", "pass123")
        self.repository.create_user("user2", "user2@example.com", "pass123")
        
        users = self.repository.list_users()
        self.assertEqual(len(users), 2)
        
        usernames = [user.username for user in users]
        self.assertIn("user1", usernames)
        self.assertIn("user2", usernames)


if __name__ == '__main__':
    print("🧪 Executando Testes Unitários - Modelos de Usuário")
    print("=" * 50)
    
    # Configuração para executar os testes
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Testes Unitários de Usuário Concluídos!")
