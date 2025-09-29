"""
Configuração do Banco de Dados MySQL
Integração com phpMyAdmin do XAMPP
"""

import mysql.connector
from mysql.connector import Error
import os
from contextlib import contextmanager

class DatabaseConfig:
    """Configuração do banco de dados MySQL"""
    
    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.port = os.getenv('DB_PORT', '3306')
        self.database = os.getenv('DB_NAME', 'todo_inteligente')
        self.user = os.getenv('DB_USER', 'root')
        self.password = os.getenv('DB_PASSWORD', '')
        
    def get_connection(self):
        """Cria conexão com o banco de dados"""
        try:
            connection = mysql.connector.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password,
                charset='utf8mb4',
                collation='utf8mb4_unicode_ci'
            )
            return connection
        except Error as e:
            print(f"Erro ao conectar com MySQL: {e}")
            return None
    
    @contextmanager
    def get_cursor(self):
        """Context manager para cursor do banco"""
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            if connection:
                cursor = connection.cursor(dictionary=True)
                yield cursor
                connection.commit()
        except Error as e:
            if connection:
                connection.rollback()
            print(f"Erro no banco de dados: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()

class DatabaseManager:
    """Gerenciador do banco de dados"""
    
    def __init__(self):
        self.config = DatabaseConfig()
        self.init_database()
    
    def init_database(self):
        """Inicializa o banco de dados e cria tabelas"""
        try:
            # Conecta sem especificar database para criar se não existir
            connection = mysql.connector.connect(
                host=self.config.host,
                port=self.config.port,
                user=self.config.user,
                password=self.config.password
            )
            cursor = connection.cursor()
            
            # Cria database se não existir
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.config.database} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            cursor.execute(f"USE {self.config.database}")
            
            # Cria tabelas
            self.create_tables(cursor)
            
            cursor.close()
            connection.close()
            
            print(f"✅ Banco de dados '{self.config.database}' inicializado com sucesso!")
            
        except Error as e:
            print(f"❌ Erro ao inicializar banco de dados: {e}")
    
    def create_tables(self, cursor):
        """Cria as tabelas do sistema"""
        
        # Tabela de usuários
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id VARCHAR(32) PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                name VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                last_login TIMESTAMP NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        # Tabela de tarefas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id VARCHAR(32) PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                description TEXT,
                user_id VARCHAR(32) NOT NULL,
                status ENUM('pending', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
                priority ENUM('low', 'medium', 'high', 'urgent') DEFAULT 'medium',
                due_date TIMESTAMP NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                completed_at TIMESTAMP NULL,
                estimated_hours DECIMAL(5,2) NULL,
                actual_hours DECIMAL(5,2) NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                INDEX idx_user_id (user_id),
                INDEX idx_status (status),
                INDEX idx_priority (priority),
                INDEX idx_due_date (due_date)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        # Tabela de tags das tarefas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS task_tags (
                id INT AUTO_INCREMENT PRIMARY KEY,
                task_id VARCHAR(32) NOT NULL,
                tag VARCHAR(50) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
                UNIQUE KEY unique_task_tag (task_id, tag),
                INDEX idx_tag (tag)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        # Tabela de logs do sistema
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                level ENUM('INFO', 'WARNING', 'ERROR') DEFAULT 'INFO',
                message TEXT NOT NULL,
                user_id VARCHAR(32) NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
                INDEX idx_level (level),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        # Tabela de estatísticas de usuários
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_statistics (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id VARCHAR(32) NOT NULL,
                date DATE NOT NULL,
                tasks_created INT DEFAULT 0,
                tasks_completed INT DEFAULT 0,
                tasks_cancelled INT DEFAULT 0,
                total_hours_worked DECIMAL(8,2) DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE KEY unique_user_date (user_id, date),
                INDEX idx_user_date (user_id, date)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        print("✅ Tabelas criadas com sucesso!")
    
    def get_connection(self):
        """Retorna conexão com o banco"""
        return self.config.get_connection()
    
    def get_cursor(self):
        """Retorna context manager para cursor"""
        return self.config.get_cursor()

# Instância global do gerenciador de banco
db_manager = DatabaseManager()
