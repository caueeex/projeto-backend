"""
Serviço de Relatórios - API REST
Microsserviço para geração de relatórios e estatísticas
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import os
from models import ReportGenerator

# Configuração da aplicação Flask
app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'sua-chave-secreta-super-segura')

# Inicialização de extensões
CORS(app)
jwt = JWTManager(app)

# Instância do gerador de relatórios
report_generator = ReportGenerator()


@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de verificação de saúde do serviço"""
    return jsonify({
        'status': 'healthy',
        'service': 'report_service'
    }), 200


@app.route('/reports/stats', methods=['GET'])
@jwt_required()
def get_task_stats():
    """
    Endpoint para obter estatísticas básicas das tarefas
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        stats = report_generator.get_user_task_stats(user_id, token)
        
        return jsonify({
            'stats': {
                'total_tasks': stats.total_tasks,
                'completed_tasks': stats.completed_tasks,
                'pending_tasks': stats.pending_tasks,
                'in_progress_tasks': stats.in_progress_tasks,
                'cancelled_tasks': stats.cancelled_tasks,
                'overdue_tasks': stats.overdue_tasks,
                'completion_rate': stats.completion_rate,
                'average_completion_time': stats.average_completion_time,
                'priority_distribution': stats.priority_distribution,
                'tasks_by_status': stats.tasks_by_status,
                'tasks_by_priority': stats.tasks_by_priority
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar estatísticas: {str(e)}'
        }), 500


@app.route('/reports/productivity', methods=['GET'])
@jwt_required()
def get_productivity_metrics():
    """
    Endpoint para obter métricas de produtividade
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        productivity = report_generator.get_user_productivity(user_id, token)
        
        return jsonify({
            'productivity': {
                'user_id': productivity.user_id,
                'username': productivity.username,
                'total_tasks_created': productivity.total_tasks_created,
                'total_tasks_completed': productivity.total_tasks_completed,
                'completion_rate': productivity.completion_rate,
                'average_task_duration': productivity.average_task_duration,
                'most_productive_day': productivity.most_productive_day,
                'tasks_created_this_week': productivity.tasks_created_this_week,
                'tasks_completed_this_week': productivity.tasks_completed_this_week
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar métricas de produtividade: {str(e)}'
        }), 500


@app.route('/reports/charts/completion', methods=['GET'])
@jwt_required()
def get_completion_chart():
    """
    Endpoint para obter dados do gráfico de conclusão de tarefas
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        chart_data = report_generator.generate_completion_chart_data(user_id, token)
        
        return jsonify({
            'chart': chart_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar dados do gráfico: {str(e)}'
        }), 500


@app.route('/reports/charts/priority', methods=['GET'])
@jwt_required()
def get_priority_chart():
    """
    Endpoint para obter dados do gráfico de distribuição por prioridade
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        chart_data = report_generator.generate_priority_chart_data(user_id, token)
        
        return jsonify({
            'chart': chart_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar dados do gráfico: {str(e)}'
        }), 500


@app.route('/reports/charts/weekly', methods=['GET'])
@jwt_required()
def get_weekly_chart():
    """
    Endpoint para obter dados do gráfico de produtividade semanal
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        chart_data = report_generator.generate_weekly_productivity_data(user_id, token)
        
        return jsonify({
            'chart': chart_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar dados do gráfico: {str(e)}'
        }), 500


@app.route('/reports/overdue', methods=['GET'])
@jwt_required()
def get_overdue_analysis():
    """
    Endpoint para obter análise de tarefas atrasadas
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        overdue_data = report_generator.generate_overdue_analysis(user_id, token)
        
        return jsonify({
            'overdue_analysis': overdue_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar análise de atrasos: {str(e)}'
        }), 500


@app.route('/reports/comprehensive', methods=['GET'])
@jwt_required()
def get_comprehensive_report():
    """
    Endpoint para obter relatório completo com todas as métricas
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        report = report_generator.generate_comprehensive_report(user_id, token)
        
        return jsonify({
            'report': report
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar relatório completo: {str(e)}'
        }), 500


@app.route('/reports/export/pdf', methods=['GET'])
@jwt_required()
def export_pdf_report():
    """
    Endpoint para exportar relatório em PDF (simulado)
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        report = report_generator.generate_comprehensive_report(user_id, token)
        
        # Simulação de exportação PDF
        # Em um cenário real, aqui seria gerado um PDF usando bibliotecas como ReportLab
        
        return jsonify({
            'message': 'Relatório PDF gerado com sucesso',
            'download_url': f'/reports/download/{user_id}_report.pdf',
            'report_data': report
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao exportar relatório: {str(e)}'
        }), 500


@app.route('/reports/export/csv', methods=['GET'])
@jwt_required()
def export_csv_report():
    """
    Endpoint para exportar dados em CSV
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        stats = report_generator.get_user_task_stats(user_id, token)
        productivity = report_generator.get_user_productivity(user_id, token)
        
        # Simulação de dados CSV
        csv_data = f"""Usuario,Total Tarefas,Tarefas Concluidas,Taxa Conclusao,Media Duracao
{productivity.username},{stats.total_tasks},{stats.completed_tasks},{stats.completion_rate}%,{stats.average_completion_time or 'N/A'}"""
        
        return jsonify({
            'message': 'Dados CSV gerados com sucesso',
            'download_url': f'/reports/download/{user_id}_data.csv',
            'csv_data': csv_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao exportar dados CSV: {str(e)}'
        }), 500


@app.route('/reports/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_data():
    """
    Endpoint para obter dados do dashboard principal
    """
    try:
        user_id = get_jwt_identity()
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        
        # Busca dados essenciais para o dashboard
        stats = report_generator.get_user_task_stats(user_id, token)
        productivity = report_generator.get_user_productivity(user_id, token)
        completion_chart = report_generator.generate_completion_chart_data(user_id, token)
        priority_chart = report_generator.generate_priority_chart_data(user_id, token)
        overdue_analysis = report_generator.generate_overdue_analysis(user_id, token)
        
        dashboard_data = {
            'summary': {
                'total_tasks': stats.total_tasks,
                'completed_tasks': stats.completed_tasks,
                'pending_tasks': stats.pending_tasks,
                'overdue_tasks': stats.overdue_tasks,
                'completion_rate': stats.completion_rate
            },
            'productivity': {
                'tasks_this_week': productivity.tasks_created_this_week,
                'completed_this_week': productivity.tasks_completed_this_week,
                'most_productive_day': productivity.most_productive_day
            },
            'charts': {
                'completion': completion_chart,
                'priority': priority_chart
            },
            'alerts': {
                'overdue_count': overdue_analysis['total_overdue'],
                'average_delay': overdue_analysis['average_delay_days']
            }
        }
        
        return jsonify({
            'dashboard': dashboard_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': f'Erro ao gerar dados do dashboard: {str(e)}'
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
    print("🚀 Iniciando Serviço de Relatórios...")
    print("📡 Endpoints disponíveis:")
    print("   GET  /reports/stats - Estatísticas básicas")
    print("   GET  /reports/productivity - Métricas de produtividade")
    print("   GET  /reports/charts/completion - Gráfico de conclusão")
    print("   GET  /reports/charts/priority - Gráfico de prioridades")
    print("   GET  /reports/charts/weekly - Gráfico semanal")
    print("   GET  /reports/overdue - Análise de atrasos")
    print("   GET  /reports/comprehensive - Relatório completo")
    print("   GET  /reports/export/pdf - Exportar PDF")
    print("   GET  /reports/export/csv - Exportar CSV")
    print("   GET  /reports/dashboard - Dados do dashboard")
    print("   GET  /health - Status do serviço")
    
    app.run(host='0.0.0.0', port=5003, debug=True)
