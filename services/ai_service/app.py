"""
Serviço de IA - API REST
Microsserviço para classificação de prioridades e sugestões inteligentes
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import os
from models import AIPriorityClassifier, TaskFeatures, PriorityLevel
from datetime import datetime

# Configuração da aplicação Flask
app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'sua-chave-secreta-super-segura')

# Inicialização de extensões
CORS(app)
jwt = JWTManager(app)

# Instância do classificador de IA
ai_classifier = AIPriorityClassifier()


@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de verificação de saúde do serviço"""
    return jsonify({
        'status': 'healthy',
        'service': 'ai_service',
        'ai_model': 'PriorityClassifier v1.0'
    }), 200


@app.route('/ai/classify-priority', methods=['POST'])
@jwt_required()
def classify_task_priority():
    """
    Endpoint para classificar prioridade de uma tarefa específica
    
    Body JSON:
    {
        "task_id": "string",
        "title": "string",
        "description": "string",
        "due_date": "YYYY-MM-DDTHH:MM:SS" (opcional),
        "estimated_hours": number (opcional),
        "tags": ["string"] (opcional)
    }
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        data = request.get_json()
        
        if not data or 'title' not in data:
            return jsonify({
                'error': 'Título da tarefa é obrigatório'
            }), 400
        
        # Converte dados para TaskFeatures
        due_date = None
        if data.get('due_date'):
            try:
                due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
            except ValueError:
                return jsonify({
                    'error': 'Formato de data inválido'
                }), 400
        
        task_features = TaskFeatures(
            title=data['title'],
            description=data.get('description', ''),
            due_date=due_date,
            created_at=datetime.now(),
            estimated_hours=data.get('estimated_hours'),
            tags=data.get('tags', []),
            user_id=user_id,
            current_priority=data.get('current_priority', 'medium')
        )
        
        # Classifica prioridade
        suggestion = ai_classifier.classify_priority(task_features, user_id, token)
        
        return jsonify({
            'suggestion': {
                'task_id': data.get('task_id'),
                'suggested_priority': suggestion.suggested_priority.value,
                'confidence': suggestion.confidence,
                'reasoning': suggestion.reasoning,
                'factors': suggestion.factors
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro na classificação de prioridade: {str(e)}'
        }), 500


@app.route('/ai/suggest-priorities', methods=['GET'])
@jwt_required()
def suggest_all_priorities():
    """
    Endpoint para sugerir prioridades para todas as tarefas pendentes
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        suggestions = ai_classifier.suggest_task_priorities(user_id, token)
        
        return jsonify({
            'suggestions': [
                {
                    'task_id': s.task_id,
                    'suggested_priority': s.suggested_priority.value,
                    'confidence': s.confidence,
                    'reasoning': s.reasoning,
                    'factors': s.factors
                }
                for s in suggestions
            ],
            'total_suggestions': len(suggestions)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar sugestões de prioridade: {str(e)}'
        }), 500


@app.route('/ai/workload-analysis', methods=['GET'])
@jwt_required()
def get_workload_analysis():
    """
    Endpoint para análise da carga de trabalho do usuário
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        workload = ai_classifier.get_user_workload_analysis(user_id, token)
        
        return jsonify({
            'workload': {
                'user_id': workload.user_id,
                'total_pending_tasks': workload.total_pending_tasks,
                'overdue_tasks': workload.overdue_tasks,
                'high_priority_tasks': workload.high_priority_tasks,
                'average_completion_time': workload.average_completion_time,
                'workload_score': workload.workload_score
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro na análise de carga de trabalho: {str(e)}'
        }), 500


@app.route('/ai/recommendations', methods=['GET'])
@jwt_required()
def get_smart_recommendations():
    """
    Endpoint para obter recomendações inteligentes
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        recommendations = ai_classifier.generate_smart_recommendations(user_id, token)
        
        return jsonify({
            'recommendations': recommendations
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar recomendações: {str(e)}'
        }), 500


@app.route('/ai/optimize-schedule', methods=['POST'])
@jwt_required()
def optimize_schedule():
    """
    Endpoint para otimizar agenda de tarefas
    
    Body JSON:
    {
        "available_hours": number,
        "focus_periods": ["morning", "afternoon", "evening"] (opcional)
    }
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        data = request.get_json()
        
        if not data or 'available_hours' not in data:
            return jsonify({
                'error': 'Horas disponíveis são obrigatórias'
            }), 400
        
        available_hours = data['available_hours']
        focus_periods = data.get('focus_periods', ['morning', 'afternoon'])
        
        # Busca tarefas pendentes
        suggestions = ai_classifier.suggest_task_priorities(user_id, token)
        workload = ai_classifier.get_user_workload_analysis(user_id, token)
        
        # Simula otimização de agenda
        optimized_schedule = []
        remaining_hours = available_hours
        
        for suggestion in suggestions:
            if remaining_hours <= 0:
                break
            
            # Simula estimativa de horas baseada na prioridade
            estimated_hours = 1.0
            if suggestion.suggested_priority == PriorityLevel.URGENT:
                estimated_hours = 2.0
            elif suggestion.suggested_priority == PriorityLevel.HIGH:
                estimated_hours = 1.5
            elif suggestion.suggested_priority == PriorityLevel.MEDIUM:
                estimated_hours = 1.0
            else:
                estimated_hours = 0.5
            
            if estimated_hours <= remaining_hours:
                optimized_schedule.append({
                    'task_id': suggestion.task_id,
                    'priority': suggestion.suggested_priority.value,
                    'estimated_hours': estimated_hours,
                    'confidence': suggestion.confidence,
                    'reasoning': suggestion.reasoning
                })
                remaining_hours -= estimated_hours
        
        return jsonify({
            'optimized_schedule': optimized_schedule,
            'total_scheduled_hours': available_hours - remaining_hours,
            'remaining_hours': remaining_hours,
            'efficiency_score': round((available_hours - remaining_hours) / available_hours * 100, 2)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro na otimização da agenda: {str(e)}'
        }), 500


@app.route('/ai/predict-completion', methods=['POST'])
@jwt_required()
def predict_completion_time():
    """
    Endpoint para prever tempo de conclusão de uma tarefa
    
    Body JSON:
    {
        "title": "string",
        "description": "string",
        "estimated_hours": number (opcional),
        "priority": "low|medium|high|urgent" (opcional)
    }
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        data = request.get_json()
        
        if not data or 'title' not in data:
            return jsonify({
                'error': 'Título da tarefa é obrigatório'
            }), 400
        
        # Simula predição baseada em características da tarefa
        title_length = len(data['title'])
        desc_length = len(data.get('description', ''))
        estimated_hours = data.get('estimated_hours', 1.0)
        priority = data.get('priority', 'medium')
        
        # Fatores de predição
        complexity_factor = 1.0
        if desc_length > 200:
            complexity_factor += 0.3
        if title_length > 50:
            complexity_factor += 0.2
        
        priority_factor = {
            'urgent': 0.8,    # Mais rápido devido à urgência
            'high': 0.9,
            'medium': 1.0,
            'low': 1.2        # Mais lento, menor prioridade
        }.get(priority, 1.0)
        
        # Predição final
        predicted_hours = estimated_hours * complexity_factor * priority_factor
        
        # Adiciona fator de aleatoriedade para simular IA real
        import random
        random_factor = random.uniform(0.8, 1.2)
        predicted_hours *= random_factor
        
        confidence = 0.7 + (random.random() * 0.2)  # 70-90% de confiança
        
        return jsonify({
            'prediction': {
                'predicted_hours': round(predicted_hours, 2),
                'confidence': round(confidence, 2),
                'factors': {
                    'complexity_factor': round(complexity_factor, 2),
                    'priority_factor': priority_factor,
                    'base_estimate': estimated_hours
                },
                'recommendations': [
                    'Quebrar em subtarefas menores' if predicted_hours > 4 else 'Tarefa bem dimensionada',
                    'Focar em tarefas de alta prioridade primeiro' if priority in ['urgent', 'high'] else 'Pode ser executada quando houver tempo'
                ]
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro na predição de tempo: {str(e)}'
        }), 500


@app.route('/ai/insights', methods=['GET'])
@jwt_required()
def get_ai_insights():
    """
    Endpoint para obter insights gerais da IA sobre o usuário
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        # Gera insights baseados na análise
        workload = ai_classifier.get_user_workload_analysis(user_id, token)
        recommendations = ai_classifier.generate_smart_recommendations(user_id, token)
        
        # Calcula insights adicionais
        productivity_score = 0
        if workload.total_pending_tasks > 0:
            completion_rate = (workload.total_pending_tasks - workload.overdue_tasks) / workload.total_pending_tasks
            productivity_score = completion_rate * 100
        
        efficiency_trend = "melhorando" if workload.workload_score < 0.7 else "precisa de atenção"
        
        insights = {
            'productivity_score': round(productivity_score, 2),
            'efficiency_trend': efficiency_trend,
            'workload_status': 'sobrecarregado' if workload.workload_score > 0.8 else 'equilibrado' if workload.workload_score > 0.4 else 'leve',
            'key_insights': [
                f"Você tem {workload.total_pending_tasks} tarefas pendentes",
                f"Taxa de produtividade: {productivity_score:.1f}%",
                f"Tempo médio por tarefa: {workload.average_completion_time}h",
                f"Status da carga: {efficiency_trend}"
            ],
            'recommendations': recommendations['recommendations'],
            'ai_confidence': 0.85  # Simula confiança da IA
        }
        
        return jsonify({
            'insights': insights
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar insights: {str(e)}'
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
    print("🤖 Iniciando Serviço de IA...")
    print("📡 Endpoints disponíveis:")
    print("   POST /ai/classify-priority - Classificar prioridade de tarefa")
    print("   GET  /ai/suggest-priorities - Sugerir prioridades para todas as tarefas")
    print("   GET  /ai/workload-analysis - Análise de carga de trabalho")
    print("   GET  /ai/recommendations - Recomendações inteligentes")
    print("   POST /ai/optimize-schedule - Otimizar agenda de tarefas")
    print("   POST /ai/predict-completion - Prever tempo de conclusão")
    print("   GET  /ai/insights - Insights gerais da IA")
    print("   GET  /health - Status do serviço")
    
    app.run(host='0.0.0.0', port=5004, debug=True)
