"""
Serviço de Usuários - API REST
Microsserviço para gerenciamento de usuários
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import timedelta
import os
from models import User, UserRepository

# Configuração da aplicação Flask
app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'sua-chave-secreta-super-segura')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Inicialização de extensões
CORS(app)
jwt = JWTManager(app)

# Repositório de usuários (em memória para simplicidade)
user_repository = UserRepository()

# Criação de usuário administrador padrão
try:
    admin_user = user_repository.create_user(
        username="admin",
        email="admin@sistema.com",
        password="admin123",
        name="Administrador do Sistema"
    )
    print(f"Usuário administrador criado: {admin_user.username}")
except ValueError:
    print("Usuário administrador já existe")


@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de verificação de saúde do serviço"""
    return jsonify({
        'status': 'healthy',
        'service': 'user_service',
        'users_count': user_repository.get_user_count()
    }), 200


@app.route('/users/register', methods=['POST'])
def register_user():
    """
    Endpoint para registro de novos usuários
    
    Body JSON:
    {
        "username": "string",
        "email": "string", 
        "password": "string",
        "name": "string" (opcional)
    }
    """
    try:
        data = request.get_json()
        
        # Validação de dados obrigatórios
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if not data or field not in data:
                return jsonify({
                    'error': f'Campo obrigatório: {field}'
                }), 400
        
        # Validação de formato de email básico
        if '@' not in data['email']:
            return jsonify({
                'error': 'Formato de email inválido'
            }), 400
        
        # Validação de tamanho da senha
        if len(data['password']) < 6:
            return jsonify({
                'error': 'Senha deve ter pelo menos 6 caracteres'
            }), 400
        
        # Criação do usuário
        user = user_repository.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            name=data.get('name', '')
        )
        
        return jsonify({
            'message': 'Usuário criado com sucesso',
            'user': user.to_dict()
        }), 201
        
    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 409
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/users/login', methods=['POST'])
def login_user():
    """
    Endpoint para login de usuários
    
    Body JSON:
    {
        "username": "string",
        "password": "string"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({
                'error': 'Username e password são obrigatórios'
            }), 400
        
        # Busca usuário por username
        user = user_repository.get_user_by_username(data['username'])
        
        if not user:
            return jsonify({
                'error': 'Usuário não encontrado'
            }), 404
        
        if not user.is_active:
            return jsonify({
                'error': 'Conta desativada'
            }), 403
        
        # Verifica senha
        if not user.verify_password(data['password']):
            return jsonify({
                'error': 'Senha incorreta'
            }), 401
        
        # Atualiza último login
        user.update_last_login()
        
        # Gera token JWT
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'Login realizado com sucesso',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/users/profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    """
    Endpoint para obter perfil do usuário autenticado
    Requer token JWT válido
    """
    try:
        user_id = get_jwt_identity()
        user = user_repository.get_user_by_id(user_id)
        
        if not user:
            return jsonify({
                'error': 'Usuário não encontrado'
            }), 404
        
        return jsonify({
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/users/profile', methods=['PUT'])
@jwt_required()
def update_user_profile():
    """
    Endpoint para atualizar perfil do usuário autenticado
    Requer token JWT válido
    
    Body JSON:
    {
        "name": "string",
        "email": "string"
    }
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'Dados para atualização são obrigatórios'
            }), 400
        
        # Validação de email se fornecido
        if 'email' in data and '@' not in data['email']:
            return jsonify({
                'error': 'Formato de email inválido'
            }), 400
        
        user = user_repository.update_user(user_id, **data)
        
        if not user:
            return jsonify({
                'error': 'Usuário não encontrado'
            }), 404
        
        return jsonify({
            'message': 'Perfil atualizado com sucesso',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/users/<user_id>', methods=['GET'])
@jwt_required()
def get_user_by_id(user_id):
    """
    Endpoint para obter dados de um usuário específico
    Requer token JWT válido
    """
    try:
        current_user_id = get_jwt_identity()
        user = user_repository.get_user_by_id(user_id)
        
        if not user:
            return jsonify({
                'error': 'Usuário não encontrado'
            }), 404
        
        # Por segurança, só retorna dados básicos de outros usuários
        user_data = user.to_dict()
        if current_user_id != user_id:
            # Remove informações sensíveis
            user_data.pop('last_login', None)
        
        return jsonify({
            'user': user_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/users', methods=['GET'])
@jwt_required()
def list_users():
    """
    Endpoint para listar todos os usuários
    Requer token JWT válido
    """
    try:
        users = user_repository.list_users()
        users_data = [user.to_dict() for user in users]
        
        return jsonify({
            'users': users_data,
            'total': len(users_data)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/users/<user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    """
    Endpoint para deletar usuário
    Requer token JWT válido
    """
    try:
        current_user_id = get_jwt_identity()
        
        # Impede auto-exclusão por segurança
        if current_user_id == user_id:
            return jsonify({
                'error': 'Não é possível deletar sua própria conta'
            }), 400
        
        success = user_repository.delete_user(user_id)
        
        if not success:
            return jsonify({
                'error': 'Usuário não encontrado'
            }), 404
        
        return jsonify({
            'message': 'Usuário deletado com sucesso'
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handler para rotas não encontradas"""
    return jsonify({
        'error': 'Endpoint não encontrado'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handler para erros internos do servidor"""
    return jsonify({
        'error': 'Erro interno do servidor'
    }), 500


if __name__ == '__main__':
    print("🚀 Iniciando Serviço de Usuários...")
    print("📡 Endpoints disponíveis:")
    print("   POST /users/register - Registrar usuário")
    print("   POST /users/login - Login")
    print("   GET  /users/profile - Perfil do usuário")
    print("   PUT  /users/profile - Atualizar perfil")
    print("   GET  /users - Listar usuários")
    print("   GET  /users/<id> - Obter usuário por ID")
    print("   DELETE /users/<id> - Deletar usuário")
    print("   GET  /health - Status do serviço")
    
    app.run(host='0.0.0.0', port=5001, debug=True)
