"""
Serviço de Tarefas - API REST
Microsserviço para gerenciamento de tarefas
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
import os
from models import Task, TaskRepository, TaskStatus, TaskPriority

# Configuração da aplicação Flask
app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'sua-chave-secreta-super-segura')

# Inicialização de extensões
CORS(app)
jwt = JWTManager(app)

# Repositório de tarefas (em memória para simplicidade)
task_repository = TaskRepository()


@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de verificação de saúde do serviço"""
    return jsonify({
        'status': 'healthy',
        'service': 'task_service',
        'tasks_count': len(task_repository.get_all_tasks())
    }), 200


@app.route('/tasks', methods=['POST'])
@jwt_required()
def create_task():
    """
    Endpoint para criar nova tarefa
    
    Body JSON:
    {
        "title": "string",
        "description": "string",
        "due_date": "YYYY-MM-DDTHH:MM:SS" (opcional),
        "priority": "low|medium|high|urgent" (opcional),
        "estimated_hours": number (opcional),
        "tags": ["string"] (opcional)
    }
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validação de dados obrigatórios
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
                    'error': 'Prioridade inválida. Use: low, medium, high ou urgent'
                }), 400
        
        # Validação de data de vencimento
        due_date = None
        if 'due_date' in data and data['due_date']:
            try:
                due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
            except ValueError:
                return jsonify({
                    'error': 'Formato de data inválido. Use: YYYY-MM-DDTHH:MM:SS'
                }), 400
        
        # Criação da tarefa
        task = task_repository.create_task(
            title=data['title'],
            description=data.get('description', ''),
            user_id=user_id,
            due_date=due_date,
            priority=priority
        )
        
        # Adiciona campos opcionais
        if 'estimated_hours' in data:
            task.set_estimated_hours(data['estimated_hours'])
        
        if 'tags' in data and isinstance(data['tags'], list):
            for tag in data['tags']:
                task.add_tag(tag)
        
        return jsonify({
            'message': 'Tarefa criada com sucesso',
            'task': task.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    """
    Endpoint para listar tarefas do usuário autenticado
    
    Query params:
    - status: Filtrar por status (pending, in_progress, completed, cancelled)
    - search: Buscar por texto
    - priority: Filtrar por prioridade
    - overdue: true/false para tarefas atrasadas
    """
    try:
        user_id = get_jwt_identity()
        
        # Filtros
        status_filter = request.args.get('status')
        search_query = request.args.get('search')
        priority_filter = request.args.get('priority')
        overdue_only = request.args.get('overdue', 'false').lower() == 'true'
        
        # Busca tarefas
        if search_query:
            tasks = task_repository.search_tasks(search_query, user_id)
        elif overdue_only:
            tasks = task_repository.get_overdue_tasks(user_id)
        else:
            status = TaskStatus(status_filter) if status_filter else None
            tasks = task_repository.get_tasks_by_user(user_id, status)
        
        # Filtro adicional por prioridade
        if priority_filter:
            try:
                priority = TaskPriority(priority_filter)
                tasks = [task for task in tasks if task.priority == priority]
            except ValueError:
                return jsonify({
                    'error': 'Prioridade inválida'
                }), 400
        
        # Ordena por prioridade e data de criação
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
    """
    Endpoint para obter tarefa específica
    """
    try:
        user_id = get_jwt_identity()
        task = task_repository.get_task_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        # Verifica se a tarefa pertence ao usuário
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
    """
    Endpoint para atualizar tarefa
    
    Body JSON:
    {
        "title": "string",
        "description": "string",
        "priority": "low|medium|high|urgent",
        "due_date": "YYYY-MM-DDTHH:MM:SS",
        "estimated_hours": number,
        "actual_hours": number
    }
    """
    try:
        user_id = get_jwt_identity()
        task = task_repository.get_task_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        # Verifica se a tarefa pertence ao usuário
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        data = request.get_json()
        if not data:
            return jsonify({
                'error': 'Dados para atualização são obrigatórios'
            }), 400
        
        # Validação de prioridade
        if 'priority' in data:
            try:
                priority = TaskPriority(data['priority'])
                data['priority'] = priority
            except ValueError:
                return jsonify({
                    'error': 'Prioridade inválida'
                }), 400
        
        # Validação de data
        if 'due_date' in data and data['due_date']:
            try:
                due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
                data['due_date'] = due_date
            except ValueError:
                return jsonify({
                    'error': 'Formato de data inválido'
                }), 400
        
        # Atualiza a tarefa
        updated_task = task_repository.update_task(task_id, **data)
        
        return jsonify({
            'message': 'Tarefa atualizada com sucesso',
            'task': updated_task.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/tasks/<task_id>/start', methods=['POST'])
@jwt_required()
def start_task(task_id):
    """
    Endpoint para iniciar tarefa
    """
    try:
        user_id = get_jwt_identity()
        task = task_repository.get_task_by_id(task_id)
        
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
    """
    Endpoint para completar tarefa
    """
    try:
        user_id = get_jwt_identity()
        task = task_repository.get_task_by_id(task_id)
        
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


@app.route('/tasks/<task_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_task(task_id):
    """
    Endpoint para cancelar tarefa
    """
    try:
        user_id = get_jwt_identity()
        task = task_repository.get_task_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        if task.cancel_task():
            return jsonify({
                'message': 'Tarefa cancelada com sucesso',
                'task': task.to_dict()
            }), 200
        else:
            return jsonify({
                'error': 'Não é possível cancelar esta tarefa'
            }), 400
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/tasks/<task_id>/tags', methods=['POST'])
@jwt_required()
def add_tag(task_id):
    """
    Endpoint para adicionar tag à tarefa
    
    Body JSON:
    {
        "tag": "string"
    }
    """
    try:
        user_id = get_jwt_identity()
        task = task_repository.get_task_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        data = request.get_json()
        if not data or 'tag' not in data:
            return jsonify({
                'error': 'Tag é obrigatória'
            }), 400
        
        task.add_tag(data['tag'])
        
        return jsonify({
            'message': 'Tag adicionada com sucesso',
            'task': task.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/tasks/<task_id>/tags/<tag>', methods=['DELETE'])
@jwt_required()
def remove_tag(task_id, tag):
    """
    Endpoint para remover tag da tarefa
    """
    try:
        user_id = get_jwt_identity()
        task = task_repository.get_task_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        if task.remove_tag(tag):
            return jsonify({
                'message': 'Tag removida com sucesso',
                'task': task.to_dict()
            }), 200
        else:
            return jsonify({
                'error': 'Tag não encontrada'
            }), 404
        
    except Exception as e:
        return jsonify({
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500


@app.route('/tasks/<task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """
    Endpoint para deletar tarefa
    """
    try:
        user_id = get_jwt_identity()
        task = task_repository.get_task_by_id(task_id)
        
        if not task:
            return jsonify({
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task.user_id != user_id:
            return jsonify({
                'error': 'Acesso negado'
            }), 403
        
        if task_repository.delete_task(task_id):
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


@app.route('/tasks/stats', methods=['GET'])
@jwt_required()
def get_task_stats():
    """
    Endpoint para obter estatísticas das tarefas do usuário
    """
    try:
        user_id = get_jwt_identity()
        stats = task_repository.get_task_count_by_user(user_id)
        overdue_tasks = len(task_repository.get_overdue_tasks(user_id))
        
        stats['overdue'] = overdue_tasks
        
        return jsonify({
            'stats': stats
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
    print("🚀 Iniciando Serviço de Tarefas...")
    print("📡 Endpoints disponíveis:")
    print("   POST /tasks - Criar tarefa")
    print("   GET  /tasks - Listar tarefas")
    print("   GET  /tasks/<id> - Obter tarefa")
    print("   PUT  /tasks/<id> - Atualizar tarefa")
    print("   POST /tasks/<id>/start - Iniciar tarefa")
    print("   POST /tasks/<id>/complete - Completar tarefa")
    print("   POST /tasks/<id>/cancel - Cancelar tarefa")
    print("   POST /tasks/<id>/tags - Adicionar tag")
    print("   DELETE /tasks/<id>/tags/<tag> - Remover tag")
    print("   DELETE /tasks/<id> - Deletar tarefa")
    print("   GET  /tasks/stats - Estatísticas")
    print("   GET  /health - Status do serviço")
    
    app.run(host='0.0.0.0', port=5002, debug=True)
