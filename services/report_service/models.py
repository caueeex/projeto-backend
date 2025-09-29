"""
Modelos do Serviço de Relatórios
Implementação em POO para geração de relatórios e estatísticas
"""

import math
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import requests


@dataclass
class TaskStats:
    """Classe para estatísticas de tarefas"""
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    in_progress_tasks: int
    cancelled_tasks: int
    overdue_tasks: int
    completion_rate: float
    average_completion_time: Optional[float]  # em horas
    priority_distribution: Dict[str, int]
    tasks_by_status: Dict[str, int]
    tasks_by_priority: Dict[str, int]


@dataclass
class UserProductivity:
    """Classe para métricas de produtividade do usuário"""
    user_id: str
    username: str
    total_tasks_created: int
    total_tasks_completed: int
    completion_rate: float
    average_task_duration: Optional[float]
    most_productive_day: Optional[str]
    tasks_created_this_week: int
    tasks_completed_this_week: int


class ReportGenerator:
    """
    Classe para geração de relatórios
    Implementa Programação Orientada a Objetos
    """
    
    def __init__(self, task_service_url: str = "http://localhost:5002", 
                 user_service_url: str = "http://localhost:5001"):
        """
        Construtor da classe ReportGenerator
        
        Args:
            task_service_url (str): URL do serviço de tarefas
            user_service_url (str): URL do serviço de usuários
        """
        self._task_service_url = task_service_url
        self._user_service_url = user_service_url
    
    def _make_request(self, url: str, headers: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Faz requisição HTTP para os microsserviços
        
        Args:
            url (str): URL da requisição
            headers (Optional[Dict]): Headers da requisição
            
        Returns:
            Dict[str, Any]: Resposta da API
        """
        try:
            response = requests.get(url, headers=headers or {})
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro na comunicação com microsserviço: {str(e)}")
    
    def get_user_task_stats(self, user_id: str, token: str) -> TaskStats:
        """
        Gera estatísticas de tarefas para um usuário
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT para autenticação
            
        Returns:
            TaskStats: Estatísticas das tarefas
        """
        headers = {'Authorization': f'Bearer {token}'}
        
        # Busca estatísticas básicas
        stats_url = f"{self._task_service_url}/tasks/stats"
        stats_response = self._make_request(stats_url, headers)
        stats_data = stats_response['stats']
        
        # Busca todas as tarefas para cálculos mais detalhados
        tasks_url = f"{self._task_service_url}/tasks"
        tasks_response = self._make_request(tasks_url, headers)
        tasks = tasks_response['tasks']
        
        # Calcula taxa de conclusão
        completion_rate = 0.0
        if stats_data['total'] > 0:
            completion_rate = (stats_data['completed'] / stats_data['total']) * 100
        
        # Calcula tempo médio de conclusão
        completed_tasks = [task for task in tasks if task['status'] == 'completed' and task['completed_at']]
        average_completion_time = None
        
        if completed_tasks:
            total_hours = 0
            count = 0
            
            for task in completed_tasks:
                if task.get('actual_hours'):
                    total_hours += task['actual_hours']
                    count += 1
            
            if count > 0:
                average_completion_time = total_hours / count
        
        # Distribuição por prioridade
        priority_distribution = {}
        for task in tasks:
            priority = task['priority']
            priority_distribution[priority] = priority_distribution.get(priority, 0) + 1
        
        # Distribuição por status
        tasks_by_status = {
            'pending': stats_data['pending'],
            'in_progress': stats_data['in_progress'],
            'completed': stats_data['completed'],
            'cancelled': stats_data['cancelled']
        }
        
        # Distribuição por prioridade
        tasks_by_priority = {
            'low': priority_distribution.get('low', 0),
            'medium': priority_distribution.get('medium', 0),
            'high': priority_distribution.get('high', 0),
            'urgent': priority_distribution.get('urgent', 0)
        }
        
        return TaskStats(
            total_tasks=stats_data['total'],
            completed_tasks=stats_data['completed'],
            pending_tasks=stats_data['pending'],
            in_progress_tasks=stats_data['in_progress'],
            cancelled_tasks=stats_data['cancelled'],
            overdue_tasks=stats_data['overdue'],
            completion_rate=round(completion_rate, 2),
            average_completion_time=round(average_completion_time, 2) if average_completion_time else None,
            priority_distribution=priority_distribution,
            tasks_by_status=tasks_by_status,
            tasks_by_priority=tasks_by_priority
        )
    
    def get_user_productivity(self, user_id: str, token: str) -> UserProductivity:
        """
        Gera métricas de produtividade para um usuário
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT para autenticação
            
        Returns:
            UserProductivity: Métricas de produtividade
        """
        headers = {'Authorization': f'Bearer {token}'}
        
        # Busca dados do usuário
        user_url = f"{self._user_service_url}/users/{user_id}"
        user_response = self._make_request(user_url, headers)
        user_data = user_response['user']
        
        # Busca todas as tarefas do usuário
        tasks_url = f"{self._task_service_url}/tasks"
        tasks_response = self._make_request(tasks_url, headers)
        tasks = tasks_response['tasks']
        
        # Calcula métricas básicas
        total_created = len(tasks)
        total_completed = len([t for t in tasks if t['status'] == 'completed'])
        completion_rate = (total_completed / total_created * 100) if total_created > 0 else 0
        
        # Calcula duração média das tarefas
        completed_tasks = [t for t in tasks if t['status'] == 'completed' and t['actual_hours']]
        average_duration = None
        
        if completed_tasks:
            total_hours = sum(task['actual_hours'] for task in completed_tasks)
            average_duration = total_hours / len(completed_tasks)
        
        # Calcula dia mais produtivo
        tasks_by_day = {}
        for task in tasks:
            if task['created_at']:
                day = task['created_at'][:10]  # YYYY-MM-DD
                tasks_by_day[day] = tasks_by_day.get(day, 0) + 1
        
        most_productive_day = None
        if tasks_by_day:
            most_productive_day = max(tasks_by_day, key=tasks_by_day.get)
        
        # Calcula tarefas desta semana
        now = datetime.now()
        week_start = now - timedelta(days=now.weekday())
        week_start_str = week_start.strftime('%Y-%m-%d')
        
        tasks_this_week = 0
        completed_this_week = 0
        
        for task in tasks:
            if task['created_at'] and task['created_at'][:10] >= week_start_str:
                tasks_this_week += 1
                if task['status'] == 'completed':
                    completed_this_week += 1
        
        return UserProductivity(
            user_id=user_id,
            username=user_data['username'],
            total_tasks_created=total_created,
            total_tasks_completed=total_completed,
            completion_rate=round(completion_rate, 2),
            average_task_duration=round(average_duration, 2) if average_duration else None,
            most_productive_day=most_productive_day,
            tasks_created_this_week=tasks_this_week,
            tasks_completed_this_week=completed_this_week
        )
    
    def generate_completion_chart_data(self, user_id: str, token: str) -> Dict[str, Any]:
        """
        Gera dados para gráfico de conclusão de tarefas
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT para autenticação
            
        Returns:
            Dict[str, Any]: Dados para o gráfico
        """
        stats = self.get_user_task_stats(user_id, token)
        
        return {
            'labels': ['Concluídas', 'Pendentes', 'Em Progresso', 'Canceladas'],
            'data': [
                stats.completed_tasks,
                stats.pending_tasks,
                stats.in_progress_tasks,
                stats.cancelled_tasks
            ],
            'colors': ['#28a745', '#ffc107', '#17a2b8', '#dc3545']
        }
    
    def generate_priority_chart_data(self, user_id: str, token: str) -> Dict[str, Any]:
        """
        Gera dados para gráfico de distribuição por prioridade
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT para autenticação
            
        Returns:
            Dict[str, Any]: Dados para o gráfico
        """
        stats = self.get_user_task_stats(user_id, token)
        
        return {
            'labels': ['Baixa', 'Média', 'Alta', 'Urgente'],
            'data': [
                stats.tasks_by_priority['low'],
                stats.tasks_by_priority['medium'],
                stats.tasks_by_priority['high'],
                stats.tasks_by_priority['urgent']
            ],
            'colors': ['#6c757d', '#ffc107', '#fd7e14', '#dc3545']
        }
    
    def generate_weekly_productivity_data(self, user_id: str, token: str) -> Dict[str, Any]:
        """
        Gera dados de produtividade semanal
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT para autenticação
            
        Returns:
            Dict[str, Any]: Dados de produtividade semanal
        """
        headers = {'Authorization': f'Bearer {token}'}
        tasks_url = f"{self._task_service_url}/tasks"
        tasks_response = self._make_request(tasks_url, headers)
        tasks = tasks_response['tasks']
        
        # Agrupa tarefas por dia da semana
        days = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
        created_by_day = {day: 0 for day in days}
        completed_by_day = {day: 0 for day in days}
        
        for task in tasks:
            if task['created_at']:
                created_date = datetime.fromisoformat(task['created_at'].replace('Z', '+00:00'))
                day_name = days[created_date.weekday()]
                created_by_day[day_name] += 1
                
                if task['status'] == 'completed' and task['completed_at']:
                    completed_date = datetime.fromisoformat(task['completed_at'].replace('Z', '+00:00'))
                    completed_day_name = days[completed_date.weekday()]
                    completed_by_day[completed_day_name] += 1
        
        return {
            'labels': days,
            'datasets': [
                {
                    'label': 'Tarefas Criadas',
                    'data': [created_by_day[day] for day in days],
                    'backgroundColor': 'rgba(54, 162, 235, 0.6)'
                },
                {
                    'label': 'Tarefas Concluídas',
                    'data': [completed_by_day[day] for day in days],
                    'backgroundColor': 'rgba(75, 192, 192, 0.6)'
                }
            ]
        }
    
    def generate_overdue_analysis(self, user_id: str, token: str) -> Dict[str, Any]:
        """
        Gera análise de tarefas atrasadas
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT para autenticação
            
        Returns:
            Dict[str, Any]: Análise de tarefas atrasadas
        """
        headers = {'Authorization': f'Bearer {token}'}
        tasks_url = f"{self._task_service_url}/tasks?overdue=true"
        tasks_response = self._make_request(tasks_url, headers)
        overdue_tasks = tasks_response['tasks']
        
        # Agrupa por prioridade
        overdue_by_priority = {'low': 0, 'medium': 0, 'high': 0, 'urgent': 0}
        for task in overdue_tasks:
            priority = task['priority']
            overdue_by_priority[priority] += 1
        
        # Calcula dias de atraso médio
        total_delay_days = 0
        now = datetime.now()
        
        for task in overdue_tasks:
            if task['due_date']:
                due_date = datetime.fromisoformat(task['due_date'].replace('Z', '+00:00'))
                delay = (now - due_date).days
                total_delay_days += delay
        
        average_delay = total_delay_days / len(overdue_tasks) if overdue_tasks else 0
        
        return {
            'total_overdue': len(overdue_tasks),
            'overdue_by_priority': overdue_by_priority,
            'average_delay_days': round(average_delay, 1),
            'overdue_tasks': [
                {
                    'id': task['id'],
                    'title': task['title'],
                    'priority': task['priority'],
                    'due_date': task['due_date'],
                    'days_overdue': task.get('days_until_due', 0) * -1 if task.get('days_until_due') else 0
                }
                for task in overdue_tasks
            ]
        }
    
    def generate_comprehensive_report(self, user_id: str, token: str) -> Dict[str, Any]:
        """
        Gera relatório completo com todas as métricas
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT para autenticação
            
        Returns:
            Dict[str, Any]: Relatório completo
        """
        try:
            stats = self.get_user_task_stats(user_id, token)
            productivity = self.get_user_productivity(user_id, token)
            completion_chart = self.generate_completion_chart_data(user_id, token)
            priority_chart = self.generate_priority_chart_data(user_id, token)
            weekly_data = self.generate_weekly_productivity_data(user_id, token)
            overdue_analysis = self.generate_overdue_analysis(user_id, token)
            
            return {
                'user_info': {
                    'user_id': productivity.user_id,
                    'username': productivity.username
                },
                'task_statistics': {
                    'total_tasks': stats.total_tasks,
                    'completed_tasks': stats.completed_tasks,
                    'pending_tasks': stats.pending_tasks,
                    'in_progress_tasks': stats.in_progress_tasks,
                    'cancelled_tasks': stats.cancelled_tasks,
                    'overdue_tasks': stats.overdue_tasks,
                    'completion_rate': stats.completion_rate,
                    'average_completion_time': stats.average_completion_time
                },
                'productivity_metrics': {
                    'total_created': productivity.total_tasks_created,
                    'total_completed': productivity.total_tasks_completed,
                    'completion_rate': productivity.completion_rate,
                    'average_duration': productivity.average_task_duration,
                    'most_productive_day': productivity.most_productive_day,
                    'this_week_created': productivity.tasks_created_this_week,
                    'this_week_completed': productivity.tasks_completed_this_week
                },
                'charts': {
                    'completion_distribution': completion_chart,
                    'priority_distribution': priority_chart,
                    'weekly_productivity': weekly_data
                },
                'overdue_analysis': overdue_analysis,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            raise Exception(f"Erro ao gerar relatório completo: {str(e)}")
