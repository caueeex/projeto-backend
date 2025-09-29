"""
API Principal com Banco de Dados MySQL
Integração com phpMyAdmin do XAMPP
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import timedelta
import os
from models import User, Task, TaskStatus, TaskPriority
from database import db_manager

# Configuração da aplicação Flask
app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'sua-chave-secreta-super-segura')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Inicialização de extensões
CORS(app)
jwt = JWTManager(app)

# Criação de usuário administrador padrão
def create_admin_user():
    """Cria usuário administrador se não existir"""
    try:
        admin = User.get_by_username("admin")
        if not admin:
            admin = User(
                username="admin",
                email="admin@sistema.com",
                password="admin123",
                name="Administrador do Sistema"
            )
            if admin.save():
                print("✅ Usuário administrador criado com sucesso!")
            else:
                print("❌ Erro ao criar usuário administrador")
        else:
            print("ℹ️ Usuário administrador já existe")
    except Exception as e:
        print(f"❌ Erro ao verificar/criar usuário administrador: {e}")

# Cria usuário admin na inicialização
create_admin_user()

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de verificação de saúde do serviço"""
    try:
        # Testa conexão com banco
        with db_manager.get_cursor() as cursor:
            cursor.execute("SELECT COUNT(*) as user_count FROM users")
            result = cursor.fetchone()
            user_count = result['user_count']
        
        return jsonify({
            'status': 'healthy',
            'service': 'backend_mysql',
            'database': 'connected',
            'users_count': user_count
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'service': 'backend_mysql',
            'database': 'disconnected',
            'error': str(e)
        }), 500

# ==================== ENDPOINTS DE USUÁRIOS ====================

@app.route('/users/register', methods=['POST'])
def register_user():
    """Registra novo usuário"""
    try:
        data = request.get_json()
        
        # Validação de dados obrigatórios
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if not data or field not in data:
                return jsonify({
                    'error': f'Campo obrigatório: {field}'
                }), 400
        
        # Verifica se username já existe
        if User.get_by_username(data['username']):
            return jsonify({
                'error': f'Username "{data["username"]}" já existe'
            }), 409
        
        # Verifica se email já existe
        if User.get_by_email(data['email']):
            return jsonify({
                'error': f'Email "{data["email"]}" já está em uso'
            }), 409
        
        # Cria usuário
        user = User(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            name=data.get('name', '')
        )
        
        if user.save():
            return jsonify({
                'message': 'Usuário criado com sucesso',
                'user': user.to_dict()
            }), 201
        else:
            return jsonify({
                'error': 'Erro ao criar usuário'
            }), 500
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@app.route('/users/login', methods=['POST'])
def login_user():
    """Login de usuário"""
    try:
        data = request.get_json()
        
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({
                'error': 'Username e password são obrigatórios'
            }), 400
        
        # Busca usuário
        user = User.get_by_username(data['username'])
        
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
    """Obtém perfil do usuário autenticado"""
    try:
        user_id = get_jwt_identity()
        user = User.get_by_id(user_id)
        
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

# ==================== ENDPOINTS DE TAREFAS ====================

@app.route('/tasks', methods=['POST'])
@jwt_required()
def create_task():
    """Cria nova tarefa"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or 'title' not in data:
            return jsonify({
                'error': 'Título é obrigatório'
            }), 400
        
        # Validação de prioridade
        priority = TaskPriority.MEDIUM
        if 'priority' in data:
            try:
                priority = TaskPriority(data['priority'])
            except ValueError:
                return jsonify({
                    'error': 'Prioridade inválida'
                }), 400
        
        # Validação de data
        due_date = None
        if 'due_date' in data and data['due_date']:
            try:
                from datetime import datetime
                due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
            except ValueError:
                return jsonify({
                    'error': 'Formato de data inválido'
                }), 400
        
        # Cria tarefa
        task = Task(
            title=data['title'],
            description=data.get('description', ''),
            user_id=user_id,
            due_date=due_date,
            priority=priority,
            estimated_hours=data.get('estimated_hours'),
            actual_hours=data.get('actual_hours')
        )
        
        if task.save():
            # Adiciona tags se fornecidas
            if 'tags' in data and isinstance(data['tags'], list):
                for tag in data['tags']:
                    task.add_tag(tag)
            
            return jsonify({
                'message': 'Tarefa criada com sucesso',
                'task': task.to_dict()
            }), 201
        else:
            return jsonify({
                'error': 'Erro ao criar tarefa'
            }), 500
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@app.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    """Lista tarefas do usuário"""
    try:
        user_id = get_jwt_identity()
        
        # Filtros
        status_filter = request.args.get('status')
        search_query = request.args.get('search')
        priority_filter = request.args.get('priority')
        
        # Busca tarefas
        if status_filter:
            try:
                status = TaskStatus(status_filter)
                tasks = Task.get_by_user(user_id, status)
            except ValueError:
                return jsonify({
                    'error': 'Status inválido'
                }), 400
        else:
            tasks = Task.get_by_user(user_id)
        
        # Filtro por prioridade
        if priority_filter:
            try:
                priority = TaskPriority(priority_filter)
                tasks = [task for task in tasks if task.priority == priority]
            except ValueError:
                return jsonify({
                    'error': 'Prioridade inválida'
                }), 400
        
        # Filtro por busca
        if search_query:
            tasks = [task for task in tasks if 
                    search_query.lower() in task.title.lower() or 
                    search_query.lower() in task.description.lower() or
                    any(search_query.lower() in tag.lower() for tag in task.tags)]
        
        # Ordena por prioridade e data
        tasks.sort(key=lambda t: (
            ['urgent', 'high', 'medium', 'low'].index(t.priority.value),
            t.created_at
        ))
        
        return jsonify({
            'tasks': [task.to_dict() for task in tasks],
            'total': len(tasks)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@app.route('/tasks/<task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    """Obtém tarefa específica"""
    try:
        user_id = get_jwt_identity()
        task = Task.get_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        return jsonify({
            'task': task.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@app.route('/tasks/<task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    """Atualiza tarefa"""
    try:
        user_id = get_jwt_identity()
        task = Task.get_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        data = request.get_json()
        if not data:
            return jsonify({
                'error': 'Dados para atualização são obrigatórios'
            }), 400
        
        # Atualiza campos
        if 'title' in data:
            task._title = data['title']
        if 'description' in data:
            task._description = data['description']
        if 'priority' in data:
            try:
                task._priority = TaskPriority(data['priority'])
            except ValueError:
                return jsonify({
                    'error': 'Prioridade inválida'
                }), 400
        if 'due_date' in data:
            if data['due_date']:
                try:
                    from datetime import datetime
                    task._due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
                except ValueError:
                    return jsonify({
                        'error': 'Formato de data inválido'
                    }), 400
            else:
                task._due_date = None
        if 'estimated_hours' in data:
            task._estimated_hours = data['estimated_hours']
        if 'actual_hours' in data:
            task._actual_hours = data['actual_hours']
        
        task._updated_at = datetime.now()
        
        if task.update():
            return jsonify({
                'message': 'Tarefa atualizada com sucesso',
                'task': task.to_dict()
            }), 200
        else:
            return jsonify({
                'error': 'Erro ao atualizar tarefa'
            }), 500
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@app.route('/tasks/<task_id>/start', methods=['POST'])
@jwt_required()
def start_task(task_id):
    """Inicia tarefa"""
    try:
        user_id = get_jwt_identity()
        task = Task.get_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        if task.start_task():
            return jsonify({
                'message': 'Tarefa iniciada com sucesso',
                'task': task.to_dict()
            }), 200
        else:
            return jsonify({
                'error': 'Não é possível iniciar esta tarefa'
            }), 400
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@app.route('/tasks/<task_id>/complete', methods=['POST'])
@jwt_required()
def complete_task(task_id):
    """Completa tarefa"""
    try:
        user_id = get_jwt_identity()
        task = Task.get_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        if task.complete_task():
            return jsonify({
                'message': 'Tarefa completada com sucesso',
                'task': task.to_dict()
            }), 200
        else:
            return jsonify({
                'error': 'Não é possível completar esta tarefa'
            }), 400
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@app.route('/tasks/<task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """Deleta tarefa"""
    try:
        user_id = get_jwt_identity()
        task = Task.get_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        if task.delete():
            return jsonify({
                'message': 'Tarefa deletada com sucesso'
            }), 200
        else:
            return jsonify({
                'error': 'Erro ao deletar tarefa'
            }), 500
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

# ==================== ENDPOINTS DE ESTATÍSTICAS ====================

@app.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    """Obtém estatísticas do usuário"""
    try:
        user_id = get_jwt_identity()
        
        with db_manager.get_cursor() as cursor:
            # Conta tarefas por status
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
                    SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending,
                    SUM(CASE WHEN status = 'in_progress' THEN 1 ELSE 0 END) as in_progress,
                    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) as cancelled,
                    SUM(CASE WHEN due_date < NOW() AND status NOT IN ('completed', 'cancelled') THEN 1 ELSE 0 END) as overdue
                FROM tasks WHERE user_id = %s
            """, (user_id,))
            
            stats = cursor.fetchone()
            
            # Calcula taxa de conclusão
            completion_rate = 0
            if stats['total'] > 0:
                completion_rate = (stats['completed'] / stats['total']) * 100
            
            return jsonify({
                'stats': {
                    'total_tasks': stats['total'],
                    'completed_tasks': stats['completed'],
                    'pending_tasks': stats['pending'],
                    'in_progress_tasks': stats['in_progress'],
                    'cancelled_tasks': stats['cancelled'],
                    'overdue_tasks': stats['overdue'],
                    'completion_rate': round(completion_rate, 2)
                }
            }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

# ==================== ENDPOINTS DE ADMINISTRAÇÃO ====================

@app.route('/admin/users', methods=['GET'])
@jwt_required()
def get_all_users():
    """Lista todos os usuários (admin)"""
    try:
        user_id = get_jwt_identity()
        current_user = User.get_by_id(user_id)
        
        if not current_user or current_user.username != 'admin':
            return jsonify({
                'error': 'Acesso negado - apenas administradores'
            }), 403
        
        users = User.get_all()
        return jsonify({
            'users': [user.to_dict() for user in users],
            'total': len(users)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@app.route('/admin/database/info', methods=['GET'])
@jwt_required()
def get_database_info():
    """Informações do banco de dados (admin)"""
    try:
        user_id = get_jwt_identity()
        current_user = User.get_by_id(user_id)
        
        if not current_user or current_user.username != 'admin':
            return jsonify({
                'error': 'Acesso negado - apenas administradores'
            }), 403
        
        with db_manager.get_cursor() as cursor:
            # Informações gerais
            cursor.execute("SELECT COUNT(*) as user_count FROM users")
            user_count = cursor.fetchone()['user_count']
            
            cursor.execute("SELECT COUNT(*) as task_count FROM tasks")
            task_count = cursor.fetchone()['task_count']
            
            cursor.execute("SELECT COUNT(*) as tag_count FROM task_tags")
            tag_count = cursor.fetchone()['tag_count']
            
            # Tamanho do banco
            cursor.execute("""
                SELECT 
                    ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS 'DB Size in MB'
                FROM information_schema.tables 
                WHERE table_schema = %s
            """, (db_manager.config.database,))
            db_size = cursor.fetchone()['DB Size in MB']
            
            return jsonify({
                'database_info': {
                    'database_name': db_manager.config.database,
                    'host': db_manager.config.host,
                    'port': db_manager.config.port,
                    'users_count': user_count,
                    'tasks_count': task_count,
                    'tags_count': tag_count,
                    'database_size_mb': db_size
                }
            }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

if __name__ == '__main__':
    print("🚀 Iniciando Backend com MySQL...")
    print("📡 Endpoints disponíveis:")
    print("   POST /users/register - Registrar usuário")
    print("   POST /users/login - Login")
    print("   GET  /users/profile - Perfil do usuário")
    print("   POST /tasks - Criar tarefa")
    print("   GET  /tasks - Listar tarefas")
    print("   GET  /tasks/<id> - Obter tarefa")
    print("   PUT  /tasks/<id> - Atualizar tarefa")
    print("   POST /tasks/<id>/start - Iniciar tarefa")
    print("   POST /tasks/<id>/complete - Completar tarefa")
    print("   DELETE /tasks/<id> - Deletar tarefa")
    print("   GET  /stats - Estatísticas")
    print("   GET  /admin/users - Listar usuários (admin)")
    print("   GET  /admin/database/info - Info do banco (admin)")
    print("   GET  /health - Status do serviço")
    print("\n💾 Banco de dados: MySQL (phpMyAdmin)")
    print("🌐 Acesse: http://localhost/phpmyadmin")
    
    app.run(host='0.0.0.0', port=5000, debug=True)

