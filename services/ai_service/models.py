"""
Modelos do Serviço de IA
Implementação em POO para classificação de prioridades e sugestões inteligentes
"""

import random
import math
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import requests


class PriorityLevel(Enum):
    """Níveis de prioridade para classificação"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


@dataclass
class TaskFeatures:
    """Características de uma tarefa para análise de IA"""
    title: str
    description: str
    due_date: Optional[datetime]
    created_at: datetime
    estimated_hours: Optional[float]
    tags: List[str]
    user_id: str
    current_priority: str


@dataclass
class PrioritySuggestion:
    """Sugestão de prioridade gerada pela IA"""
    task_id: str
    suggested_priority: PriorityLevel
    confidence: float
    reasoning: str
    factors: Dict[str, float]


@dataclass
class UserWorkload:
    """Carga de trabalho do usuário"""
    user_id: str
    total_pending_tasks: int
    overdue_tasks: int
    high_priority_tasks: int
    average_completion_time: float
    workload_score: float


class AIPriorityClassifier:
    """
    Classe para classificação de prioridades usando IA
    Implementa Programação Orientada a Objetos
    """
    
    def __init__(self, task_service_url: str = "http://localhost:5002"):
        """
        Construtor da classe AIPriorityClassifier
        
        Args:
            task_service_url (str): URL do serviço de tarefas
        """
        self._task_service_url = task_service_url
        self._priority_weights = {
            'urgency': 0.3,      # Urgência baseada no prazo
            'workload': 0.25,    # Carga de trabalho do usuário
            'complexity': 0.2,   # Complexidade estimada
            'importance': 0.15,  # Importância baseada em palavras-chave
            'deadline': 0.1      # Proximidade do prazo
        }
    
    def _make_request(self, url: str, headers: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Faz requisição HTTP para o serviço de tarefas
        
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
            raise Exception(f"Erro na comunicação com serviço de tarefas: {str(e)}")
    
    def _calculate_urgency_score(self, task: TaskFeatures) -> float:
        """
        Calcula score de urgência baseado no prazo
        
        Args:
            task (TaskFeatures): Características da tarefa
            
        Returns:
            float: Score de urgência (0-1)
        """
        if not task.due_date:
            return 0.3  # Score médio para tarefas sem prazo
        
        now = datetime.now()
        time_until_due = (task.due_date - now).total_seconds() / 3600  # em horas
        
        if time_until_due <= 0:
            return 1.0  # Tarefa vencida
        elif time_until_due <= 24:
            return 0.9  # Próximas 24 horas
        elif time_until_due <= 72:
            return 0.7  # Próximos 3 dias
        elif time_until_due <= 168:
            return 0.5  # Próxima semana
        else:
            return 0.2  # Mais de uma semana
    
    def _calculate_workload_score(self, user_id: str, token: str) -> float:
        """
        Calcula score de carga de trabalho do usuário
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT
            
        Returns:
            float: Score de carga de trabalho (0-1)
        """
        try:
            headers = {'Authorization': f'Bearer {token}'}
            stats_url = f"{self._task_service_url}/tasks/stats"
            stats_response = self._make_request(stats_url, headers)
            stats = stats_response['stats']
            
            # Calcula score baseado no número de tarefas pendentes
            total_pending = stats['pending'] + stats['in_progress']
            
            if total_pending == 0:
                return 0.1
            elif total_pending <= 3:
                return 0.3
            elif total_pending <= 7:
                return 0.6
            elif total_pending <= 15:
                return 0.8
            else:
                return 1.0
                
        except Exception:
            return 0.5  # Score neutro em caso de erro
    
    def _calculate_complexity_score(self, task: TaskFeatures) -> float:
        """
        Calcula score de complexidade baseado em características da tarefa
        
        Args:
            task (TaskFeatures): Características da tarefa
            
        Returns:
            float: Score de complexidade (0-1)
        """
        score = 0.0
        
        # Baseado no tamanho da descrição
        desc_length = len(task.description)
        if desc_length > 200:
            score += 0.3
        elif desc_length > 100:
            score += 0.2
        elif desc_length > 50:
            score += 0.1
        
        # Baseado nas horas estimadas
        if task.estimated_hours:
            if task.estimated_hours > 8:
                score += 0.4
            elif task.estimated_hours > 4:
                score += 0.3
            elif task.estimated_hours > 2:
                score += 0.2
            else:
                score += 0.1
        
        # Baseado no número de tags (mais tags = mais complexa)
        tag_count = len(task.tags)
        if tag_count > 5:
            score += 0.3
        elif tag_count > 3:
            score += 0.2
        elif tag_count > 1:
            score += 0.1
        
        return min(score, 1.0)
    
    def _calculate_importance_score(self, task: TaskFeatures) -> float:
        """
        Calcula score de importância baseado em palavras-chave
        
        Args:
            task (TaskFeatures): Características da tarefa
            
        Returns:
            float: Score de importância (0-1)
        """
        high_importance_words = [
            'urgente', 'urgent', 'crítico', 'critical', 'importante', 'important',
            'prioridade', 'priority', 'deadline', 'prazo', 'final', 'finalize',
            'apresentação', 'presentation', 'reunião', 'meeting', 'cliente', 'client'
        ]
        
        medium_importance_words = [
            'revisar', 'review', 'atualizar', 'update', 'melhorar', 'improve',
            'otimizar', 'optimize', 'refatorar', 'refactor', 'testar', 'test'
        ]
        
        text = (task.title + ' ' + task.description).lower()
        
        high_count = sum(1 for word in high_importance_words if word in text)
        medium_count = sum(1 for word in medium_importance_words if word in text)
        
        score = (high_count * 0.3) + (medium_count * 0.1)
        return min(score, 1.0)
    
    def _calculate_deadline_score(self, task: TaskFeatures) -> float:
        """
        Calcula score baseado na proximidade do prazo
        
        Args:
            task (TaskFeatures): Características da tarefa
            
        Returns:
            float: Score de proximidade do prazo (0-1)
        """
        if not task.due_date:
            return 0.0
        
        now = datetime.now()
        days_until_due = (task.due_date - now).days
        
        if days_until_due <= 0:
            return 1.0  # Vencida
        elif days_until_due <= 1:
            return 0.9  # Amanhã
        elif days_until_due <= 3:
            return 0.7  # Esta semana
        elif days_until_due <= 7:
            return 0.5  # Próxima semana
        else:
            return 0.2  # Longo prazo
    
    def classify_priority(self, task: TaskFeatures, user_id: str, token: str) -> PrioritySuggestion:
        """
        Classifica a prioridade de uma tarefa usando IA
        
        Args:
            task (TaskFeatures): Características da tarefa
            user_id (str): ID do usuário
            token (str): Token JWT
            
        Returns:
            PrioritySuggestion: Sugestão de prioridade
        """
        # Calcula scores individuais
        urgency_score = self._calculate_urgency_score(task)
        workload_score = self._calculate_workload_score(user_id, token)
        complexity_score = self._calculate_complexity_score(task)
        importance_score = self._calculate_importance_score(task)
        deadline_score = self._calculate_deadline_score(task)
        
        # Calcula score final ponderado
        final_score = (
            urgency_score * self._priority_weights['urgency'] +
            workload_score * self._priority_weights['workload'] +
            complexity_score * self._priority_weights['complexity'] +
            importance_score * self._priority_weights['importance'] +
            deadline_score * self._priority_weights['deadline']
        )
        
        # Adiciona fator de aleatoriedade para simular IA real
        random_factor = random.uniform(-0.1, 0.1)
        final_score = max(0, min(1, final_score + random_factor))
        
        # Determina prioridade baseada no score
        if final_score >= 0.8:
            suggested_priority = PriorityLevel.URGENT
            confidence = final_score
            reasoning = "Tarefa de alta urgência baseada em prazo, carga de trabalho e importância"
        elif final_score >= 0.6:
            suggested_priority = PriorityLevel.HIGH
            confidence = final_score
            reasoning = "Tarefa de alta prioridade devido a fatores de urgência e importância"
        elif final_score >= 0.4:
            suggested_priority = PriorityLevel.MEDIUM
            confidence = final_score
            reasoning = "Tarefa de prioridade média com alguns fatores de urgência"
        else:
            suggested_priority = PriorityLevel.LOW
            confidence = 1 - final_score
            reasoning = "Tarefa de baixa prioridade, pode ser executada quando houver tempo disponível"
        
        factors = {
            'urgency': urgency_score,
            'workload': workload_score,
            'complexity': complexity_score,
            'importance': importance_score,
            'deadline': deadline_score
        }
        
        return PrioritySuggestion(
            task_id=task.user_id,  # Usando user_id como identificador temporário
            suggested_priority=suggested_priority,
            confidence=round(confidence, 2),
            reasoning=reasoning,
            factors=factors
        )
    
    def suggest_task_priorities(self, user_id: str, token: str) -> List[PrioritySuggestion]:
        """
        Sugere prioridades para todas as tarefas pendentes do usuário
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT
            
        Returns:
            List[PrioritySuggestion]: Lista de sugestões de prioridade
        """
        try:
            headers = {'Authorization': f'Bearer {token}'}
            tasks_url = f"{self._task_service_url}/tasks?status=pending"
            tasks_response = self._make_request(tasks_url, headers)
            tasks = tasks_response['tasks']
            
            suggestions = []
            
            for task_data in tasks:
                # Converte dados da tarefa para TaskFeatures
                task_features = TaskFeatures(
                    title=task_data['title'],
                    description=task_data['description'],
                    due_date=datetime.fromisoformat(task_data['due_date'].replace('Z', '+00:00')) if task_data['due_date'] else None,
                    created_at=datetime.fromisoformat(task_data['created_at'].replace('Z', '+00:00')),
                    estimated_hours=task_data.get('estimated_hours'),
                    tags=task_data.get('tags', []),
                    user_id=task_data['user_id'],
                    current_priority=task_data['priority']
                )
                
                # Gera sugestão de prioridade
                suggestion = self.classify_priority(task_features, user_id, token)
                suggestion.task_id = task_data['id']  # Atualiza com ID real da tarefa
                suggestions.append(suggestion)
            
            # Ordena por prioridade sugerida e confiança
            suggestions.sort(key=lambda x: (x.suggested_priority.value, -x.confidence), reverse=True)
            
            return suggestions
            
        except Exception as e:
            raise Exception(f"Erro ao gerar sugestões de prioridade: {str(e)}")
    
    def get_user_workload_analysis(self, user_id: str, token: str) -> UserWorkload:
        """
        Analisa a carga de trabalho do usuário
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT
            
        Returns:
            UserWorkload: Análise da carga de trabalho
        """
        try:
            headers = {'Authorization': f'Bearer {token}'}
            stats_url = f"{self._task_service_url}/tasks/stats"
            stats_response = self._make_request(stats_url, headers)
            stats = stats_response['stats']
            
            # Busca tarefas para análise mais detalhada
            tasks_url = f"{self._task_service_url}/tasks"
            tasks_response = self._make_request(tasks_url, headers)
            tasks = tasks_response['tasks']
            
            # Calcula métricas
            total_pending = stats['pending'] + stats['in_progress']
            overdue_tasks = stats['overdue']
            high_priority_tasks = len([t for t in tasks if t['priority'] in ['high', 'urgent']])
            
            # Calcula tempo médio de conclusão
            completed_tasks = [t for t in tasks if t['status'] == 'completed' and t.get('actual_hours')]
            average_completion_time = 0
            if completed_tasks:
                total_hours = sum(t['actual_hours'] for t in completed_tasks)
                average_completion_time = total_hours / len(completed_tasks)
            
            # Calcula score de carga de trabalho
            workload_score = self._calculate_workload_score(user_id, token)
            
            return UserWorkload(
                user_id=user_id,
                total_pending_tasks=total_pending,
                overdue_tasks=overdue_tasks,
                high_priority_tasks=high_priority_tasks,
                average_completion_time=round(average_completion_time, 2),
                workload_score=round(workload_score, 2)
            )
            
        except Exception as e:
            raise Exception(f"Erro ao analisar carga de trabalho: {str(e)}")
    
    def generate_smart_recommendations(self, user_id: str, token: str) -> Dict[str, Any]:
        """
        Gera recomendações inteligentes para o usuário
        
        Args:
            user_id (str): ID do usuário
            token (str): Token JWT
            
        Returns:
            Dict[str, Any]: Recomendações inteligentes
        """
        try:
            # Analisa carga de trabalho
            workload = self.get_user_workload_analysis(user_id, token)
            
            # Gera sugestões de prioridade
            priority_suggestions = self.suggest_task_priorities(user_id, token)
            
            # Gera recomendações baseadas na análise
            recommendations = []
            
            if workload.overdue_tasks > 0:
                recommendations.append({
                    'type': 'urgent',
                    'title': 'Tarefas Atrasadas',
                    'message': f'Você tem {workload.overdue_tasks} tarefa(s) atrasada(s). Considere priorizá-las.',
                    'action': 'Focar em tarefas atrasadas primeiro'
                })
            
            if workload.total_pending_tasks > 10:
                recommendations.append({
                    'type': 'workload',
                    'title': 'Alta Carga de Trabalho',
                    'message': f'Você tem {workload.total_pending_tasks} tarefas pendentes. Considere delegar algumas.',
                    'action': 'Revisar e priorizar tarefas'
                })
            
            if workload.high_priority_tasks > 5:
                recommendations.append({
                    'type': 'priority',
                    'title': 'Muitas Tarefas de Alta Prioridade',
                    'message': f'Você tem {workload.high_priority_tasks} tarefas de alta prioridade. Foque nas mais urgentes.',
                    'action': 'Reorganizar prioridades'
                })
            
            # Sugestão de otimização de tempo
            if workload.average_completion_time > 4:
                recommendations.append({
                    'type': 'optimization',
                    'title': 'Otimização de Tempo',
                    'message': f'Sua média de conclusão é {workload.average_completion_time}h por tarefa. Considere quebrar tarefas grandes.',
                    'action': 'Dividir tarefas complexas em subtarefas'
                })
            
            return {
                'workload_analysis': {
                    'total_pending': workload.total_pending_tasks,
                    'overdue': workload.overdue_tasks,
                    'high_priority': workload.high_priority_tasks,
                    'average_completion_time': workload.average_completion_time,
                    'workload_score': workload.workload_score
                },
                'priority_suggestions': [
                    {
                        'task_id': s.task_id,
                        'suggested_priority': s.suggested_priority.value,
                        'confidence': s.confidence,
                        'reasoning': s.reasoning,
                        'factors': s.factors
                    }
                    for s in priority_suggestions[:5]  # Top 5 sugestões
                ],
                'recommendations': recommendations,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            raise Exception(f"Erro ao gerar recomendações inteligentes: {str(e)}")
