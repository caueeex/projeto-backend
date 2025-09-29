#!/usr/bin/env python3
"""
Script de Inicialização do Backend com MySQL
Sistema de Gerenciamento de Tarefas Inteligente
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_xampp():
    """Verifica se o XAMPP está rodando"""
    print("🔍 Verificando XAMPP...")
    
    try:
        # Tenta conectar no MySQL
        import mysql.connector
        connection = mysql.connector.connect(
            host='localhost',
            port=3306,
            user='root',
            password=''
        )
        connection.close()
        print("✅ MySQL está rodando!")
        return True
    except Exception as e:
        print("❌ MySQL não está rodando!")
        print("   Por favor, inicie o XAMPP e ative o MySQL")
        print("   Acesse: http://localhost/phpmyadmin")
        return False

def install_dependencies():
    """Instala dependências do backend"""
    print("\n📦 Instalando dependências...")
    
    try:
        # Instala dependências do backend
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"
        ], check=True)
        print("✅ Dependências instaladas com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências: {e}")
        return False

def setup_environment():
    """Configura variáveis de ambiente"""
    print("\n⚙️ Configurando ambiente...")
    
    env_file = Path("backend/.env")
    env_example = Path("backend/env_example.txt")
    
    if not env_file.exists() and env_example.exists():
        # Copia arquivo de exemplo
        with open(env_example, 'r') as src:
            with open(env_file, 'w') as dst:
                dst.write(src.read())
        print("✅ Arquivo .env criado com configurações padrão")
    else:
        print("ℹ️ Arquivo .env já existe")
    
    return True

def start_backend():
    """Inicia o backend"""
    print("\n🚀 Iniciando Backend com MySQL...")
    print("=" * 50)
    
    try:
        # Muda para o diretório backend
        os.chdir("backend")
        
        # Inicia o servidor Flask
        subprocess.run([sys.executable, "app.py"])
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Backend interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro ao iniciar backend: {e}")
    finally:
        # Volta para o diretório raiz
        os.chdir("..")

def main():
    """Função principal"""
    print("🎯 SISTEMA DE GERENCIAMENTO DE TAREFAS INTELIGENTE")
    print("🗄️ BACKEND COM MYSQL (XAMPP)")
    print("=" * 60)
    
    # Verifica se estamos no diretório correto
    if not Path("backend").exists():
        print("❌ Diretório 'backend' não encontrado!")
        print("   Execute este script na raiz do projeto")
        return 1
    
    # Verifica XAMPP
    if not check_xampp():
        print("\n💡 Para iniciar o XAMPP:")
        print("   1. Abra o XAMPP Control Panel")
        print("   2. Clique em 'Start' no MySQL")
        print("   3. Acesse http://localhost/phpmyadmin")
        print("   4. Execute este script novamente")
        return 1
    
    # Instala dependências
    if not install_dependencies():
        return 1
    
    # Configura ambiente
    if not setup_environment():
        return 1
    
    # Inicia backend
    start_backend()
    
    return 0

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)


