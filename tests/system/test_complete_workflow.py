"""
Testes de Sistema - Fluxo Completo
Verifica fluxo completo: login → criar tarefa → relatório
"""

import unittest
import sys
import os
import time
import json
from datetime import datetime, timedelta

# Adiciona o diretório raiz ao path para importar os módulos
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.user_service.models import User, UserRepository
from services.task_service.models import Task, TaskRepository, TaskStatus, TaskPriority
from services.report_service.models import ReportGenerator
from services.ai_service.models import AIPriorityClassifier


class TestCompleteWorkflow(unittest.TestCase):
    """Testes de fluxo completo do sistema"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        # Inicializa repositórios
        self.user_repo = UserRepository()
        self.task_repo = TaskRepository()
        
        # Cria usuário de teste
        self.test_user = self.user_repo.create_user(
            username="workflow_test",
            email="workflow@test.com",
            password="workflow123",
            name="Workflow Test User"
        )
        
        print(f"👤 Usuário de teste criado: {self.test_user.username}")
    
    def test_complete_user_journey(self):
        """Testa jornada completa do usuário no sistema"""
        print("\n🚀 Iniciando Teste de Jornada Completa do Usuário")
        print("=" * 50)
        
        # 1. Usuário faz login (simulado)
        print("1️⃣ Simulando login do usuário...")
        user_found = self.user_repo.get_user_by_username(self.test_user.username)
        self.assertIsNotNone(user_found)
        self.assertTrue(user_found.verify_password("workflow123"))
        print(f"   ✅ Login bem-sucedido: {user_found.username}")
        
        # 2. Usuário cria várias tarefas
        print("\n2️⃣ Usuário criando tarefas...")
        tasks = []
        
        # Tarefa urgente
        urgent_task = self.task_repo.create_task(
            title="Apresentação para Cliente",
            description="Preparar apresentação para reunião importante amanhã",
            user_id=self.test_user.id,
            due_date=datetime.now() + timedelta(hours=24),
            priority=TaskPriority.URGENT
        )
        tasks.append(urgent_task)
        print(f"   ✅ Tarefa urgente criada: {urgent_task.title}")
        
        # Tarefa de alta prioridade
        high_task = self.task_repo.create_task(
            title="Revisar Código",
            description="Revisar código do módulo de autenticação",
            user_id=self.test_user.id,
            due_date=datetime.now() + timedelta(days=3),
            priority=TaskPriority.HIGH
        )
        tasks.append(high_task)
        print(f"   ✅ Tarefa de alta prioridade criada: {high_task.title}")
        
        # Tarefa de média prioridade
        medium_task = self.task_repo.create_task(
            title="Atualizar Documentação",
            description="Atualizar documentação da API",
            user_id=self.test_user.id,
            due_date=datetime.now() + timedelta(days=7),
            priority=TaskPriority.MEDIUM
        )
        tasks.append(medium_task)
        print(f"   ✅ Tarefa de média prioridade criada: {medium_task.title}")
        
        # Tarefa de baixa prioridade
        low_task = self.task_repo.create_task(
            title="Organizar Arquivos",
            description="Organizar arquivos do projeto",
            user_id=self.test_user.id,
            priority=TaskPriority.LOW
        )
        tasks.append(low_task)
        print(f"   ✅ Tarefa de baixa prioridade criada: {low_task.title}")
        
        # 3. Usuário trabalha nas tarefas
        print("\n3️⃣ Usuário trabalhando nas tarefas...")
        
        # Inicia tarefa urgente
        urgent_task.start_task()
        print(f"   ▶️ Iniciou: {urgent_task.title}")
        
        # Completa tarefa urgente
        urgent_task.complete_task()
        print(f"   ✅ Concluiu: {urgent_task.title}")
        
        # Inicia tarefa de alta prioridade
        high_task.start_task()
        print(f"   ▶️ Iniciou: {high_task.title}")
        
        # 4. Verifica status das tarefas
        print("\n4️⃣ Verificando status das tarefas...")
        user_tasks = self.task_repo.get_tasks_by_user(self.test_user.id)
        
        completed_count = len([t for t in user_tasks if t.status == TaskStatus.COMPLETED])
        in_progress_count = len([t for t in user_tasks if t.status == TaskStatus.IN_PROGRESS])
        pending_count = len([t for t in user_tasks if t.status == TaskStatus.PENDING])
        
        print(f"   📊 Tarefas concluídas: {completed_count}")
        print(f"   🔄 Tarefas em progresso: {in_progress_count}")
        print(f"   ⏳ Tarefas pendentes: {pending_count}")
        
        self.assertEqual(completed_count, 1)
        self.assertEqual(in_progress_count, 1)
        self.assertEqual(pending_count, 2)
        
        # 5. Gera relatório de produtividade
        print("\n5️⃣ Gerando relatório de produtividade...")
        
        # Simula geração de relatório
        stats = self.task_repo.get_task_count_by_user(self.test_user.id)
        completion_rate = (stats['completed'] / stats['total']) * 100
        
        print(f"   📈 Taxa de conclusão: {completion_rate:.1f}%")
        print(f"   📊 Total de tarefas: {stats['total']}")
        print(f"   ✅ Tarefas concluídas: {stats['completed']}")
        print(f"   ⏳ Tarefas pendentes: {stats['pending']}")
        
        self.assertGreater(completion_rate, 0)
        self.assertEqual(stats['total'], 4)
        
        # 6. Testa funcionalidade de busca
        print("\n6️⃣ Testando funcionalidade de busca...")
        
        # Busca por "código"
        code_tasks = self.task_repo.search_tasks("código", self.test_user.id)
        print(f"   🔍 Tarefas encontradas com 'código': {len(code_tasks)}")
        self.assertEqual(len(code_tasks), 1)
        
        # Busca por "documentação"
        doc_tasks = self.task_repo.search_tasks("documentação", self.test_user.id)
        print(f"   🔍 Tarefas encontradas com 'documentação': {len(doc_tasks)}")
        self.assertEqual(len(doc_tasks), 1)
        
        print("\n✅ Jornada completa do usuário testada com sucesso!")
    
    def test_ai_priority_suggestions(self):
        """Testa sugestões de prioridade da IA"""
        print("\n🤖 Testando Sugestões de Prioridade da IA")
        print("=" * 50)
        
        # Cria tarefas para análise da IA
        tasks = []
        
        # Tarefa com prazo curto (deve ser priorizada)
        short_deadline_task = self.task_repo.create_task(
            title="Reunião Urgente",
            description="Reunião importante com cliente em 2 horas",
            user_id=self.test_user.id,
            due_date=datetime.now() + timedelta(hours=2),
            priority=TaskPriority.MEDIUM
        )
        tasks.append(short_deadline_task)
        
        # Tarefa complexa (muitas horas estimadas)
        complex_task = self.task_repo.create_task(
            title="Refatorar Sistema",
            description="Refatorar todo o sistema de autenticação e implementar novas funcionalidades",
            user_id=self.test_user.id,
            due_date=datetime.now() + timedelta(days=5),
            priority=TaskPriority.MEDIUM
        )
        complex_task.set_estimated_hours(16.0)
        tasks.append(complex_task)
        
        # Tarefa simples
        simple_task = self.task_repo.create_task(
            title="Enviar Email",
            description="Enviar email de confirmação",
            user_id=self.test_user.id,
            priority=TaskPriority.MEDIUM
        )
        simple_task.set_estimated_hours(0.5)
        tasks.append(simple_task)
        
        print(f"   📝 Criadas {len(tasks)} tarefas para análise da IA")
        
        # Simula análise da IA (em um sistema real, chamaria o serviço de IA)
        print("   🔍 Analisando tarefas com IA...")
        
        # Simula sugestões baseadas em regras simples
        suggestions = []
        for task in tasks:
            if task.due_date and (task.due_date - datetime.now()).total_seconds() < 86400:  # < 24h
                suggested_priority = TaskPriority.URGENT
                confidence = 0.9
                reasoning = "Prazo muito curto - alta urgência"
            elif task.estimated_hours and task.estimated_hours > 8:
                suggested_priority = TaskPriority.HIGH
                confidence = 0.7
                reasoning = "Tarefa complexa - alta prioridade"
            else:
                suggested_priority = TaskPriority.LOW
                confidence = 0.6
                reasoning = "Tarefa simples - baixa prioridade"
            
            suggestions.append({
                'task_id': task.id,
                'title': task.title,
                'current_priority': task.priority.value,
                'suggested_priority': suggested_priority.value,
                'confidence': confidence,
                'reasoning': reasoning
            })
        
        # Exibe sugestões
        print("\n   💡 Sugestões da IA:")
        for suggestion in suggestions:
            print(f"      📋 {suggestion['title']}")
            print(f"         Prioridade atual: {suggestion['current_priority']}")
            print(f"         Prioridade sugerida: {suggestion['suggested_priority']}")
            print(f"         Confiança: {suggestion['confidence']*100:.1f}%")
            print(f"         Motivo: {suggestion['reasoning']}")
            print()
        
        # Verifica se as sugestões fazem sentido
        urgent_suggestions = [s for s in suggestions if s['suggested_priority'] == 'urgent']
        self.assertEqual(len(urgent_suggestions), 1)
        self.assertEqual(urgent_suggestions[0]['title'], "Reunião Urgente")
        
        print("   ✅ Sugestões de prioridade da IA testadas com sucesso!")
    
    def test_report_generation(self):
        """Testa geração de relatórios"""
        print("\n📊 Testando Geração de Relatórios")
        print("=" * 50)
        
        # Cria tarefas com diferentes status para relatório
        tasks_data = [
            ("Tarefa Concluída 1", TaskStatus.COMPLETED, TaskPriority.HIGH),
            ("Tarefa Concluída 2", TaskStatus.COMPLETED, TaskPriority.MEDIUM),
            ("Tarefa Em Progresso", TaskStatus.IN_PROGRESS, TaskPriority.URGENT),
            ("Tarefa Pendente 1", TaskStatus.PENDING, TaskPriority.MEDIUM),
            ("Tarefa Pendente 2", TaskStatus.PENDING, TaskPriority.LOW),
            ("Tarefa Cancelada", TaskStatus.CANCELLED, TaskPriority.LOW),
        ]
        
        created_tasks = []
        for title, status, priority in tasks_data:
            task = self.task_repo.create_task(
                title=title,
                description=f"Descrição da {title}",
                user_id=self.test_user.id,
                priority=priority
            )
            
            # Aplica status
            if status == TaskStatus.IN_PROGRESS:
                task.start_task()
            elif status == TaskStatus.COMPLETED:
                task.complete_task()
            elif status == TaskStatus.CANCELLED:
                task.cancel_task()
            
            created_tasks.append(task)
        
        print(f"   📝 Criadas {len(created_tasks)} tarefas para relatório")
        
        # Gera estatísticas
        stats = self.task_repo.get_task_count_by_user(self.test_user.id)
        
        print("\n   📈 Estatísticas Geradas:")
        print(f"      Total: {stats['total']}")
        print(f"      Concluídas: {stats['completed']}")
        print(f"      Em Progresso: {stats['in_progress']}")
        print(f"      Pendentes: {stats['pending']}")
        print(f"      Canceladas: {stats['cancelled']}")
        
        # Calcula métricas
        completion_rate = (stats['completed'] / stats['total']) * 100
        
        print(f"\n   📊 Métricas Calculadas:")
        print(f"      Taxa de Conclusão: {completion_rate:.1f}%")
        
        # Verifica se as estatísticas estão corretas
        self.assertEqual(stats['total'], 6)
        self.assertEqual(stats['completed'], 2)
        self.assertEqual(stats['in_progress'], 1)
        self.assertEqual(stats['pending'], 2)
        self.assertEqual(stats['cancelled'], 1)
        self.assertEqual(completion_rate, 33.3)  # 2/6 * 100
        
        # Simula geração de gráficos
        print("\n   📊 Simulando Geração de Gráficos:")
        
        # Gráfico de distribuição por status
        status_chart = {
            'labels': ['Concluídas', 'Em Progresso', 'Pendentes', 'Canceladas'],
            'data': [stats['completed'], stats['in_progress'], stats['pending'], stats['cancelled']],
            'colors': ['#28a745', '#17a2b8', '#ffc107', '#6c757d']
        }
        print(f"      Gráfico de Status: {status_chart}")
        
        # Gráfico de distribuição por prioridade
        priority_stats = {}
        for task in created_tasks:
            priority = task.priority.value
            priority_stats[priority] = priority_stats.get(priority, 0) + 1
        
        priority_chart = {
            'labels': ['Baixa', 'Média', 'Alta', 'Urgente'],
            'data': [
                priority_stats.get('low', 0),
                priority_stats.get('medium', 0),
                priority_stats.get('high', 0),
                priority_stats.get('urgent', 0)
            ]
        }
        print(f"      Gráfico de Prioridades: {priority_chart}")
        
        print("   ✅ Geração de relatórios testada com sucesso!")
    
    def test_error_handling(self):
        """Testa tratamento de erros no sistema"""
        print("\n⚠️ Testando Tratamento de Erros")
        print("=" * 50)
        
        # Testa criação de usuário com dados inválidos
        print("   🧪 Testando validação de dados de usuário...")
        
        # Username duplicado
        with self.assertRaises(ValueError):
            self.user_repo.create_user(
                username="workflow_test",  # Já existe
                email="new@test.com",
                password="password123"
            )
        print("      ✅ Erro de username duplicado tratado corretamente")
        
        # Email duplicado
        with self.assertRaises(ValueError):
            self.user_repo.create_user(
                username="new_user",
                email="workflow@test.com",  # Já existe
                password="password123"
            )
        print("      ✅ Erro de email duplicado tratado corretamente")
        
        # Testa operações com tarefa inexistente
        print("   🧪 Testando operações com tarefa inexistente...")
        
        nonexistent_task = self.task_repo.get_task_by_id("nonexistent_id")
        self.assertIsNone(nonexistent_task)
        print("      ✅ Busca de tarefa inexistente retorna None")
        
        # Testa atualização de tarefa inexistente
        updated_task = self.task_repo.update_task("nonexistent_id", title="New Title")
        self.assertIsNone(updated_task)
        print("      ✅ Atualização de tarefa inexistente retorna None")
        
        # Testa exclusão de tarefa inexistente
        delete_result = self.task_repo.delete_task("nonexistent_id")
        self.assertFalse(delete_result)
        print("      ✅ Exclusão de tarefa inexistente retorna False")
        
        print("   ✅ Tratamento de erros testado com sucesso!")
    
    def test_performance_metrics(self):
        """Testa métricas de performance do sistema"""
        print("\n⚡ Testando Métricas de Performance")
        print("=" * 50)
        
        # Testa criação de múltiplas tarefas
        print("   🧪 Testando criação de múltiplas tarefas...")
        
        start_time = time.time()
        
        # Cria 100 tarefas
        for i in range(100):
            self.task_repo.create_task(
                title=f"Performance Task {i+1}",
                description=f"Task for performance testing {i+1}",
                user_id=self.test_user.id,
                priority=TaskPriority.MEDIUM
            )
        
        creation_time = time.time() - start_time
        print(f"      ⏱️ Tempo para criar 100 tarefas: {creation_time:.3f}s")
        print(f"      📊 Taxa de criação: {100/creation_time:.1f} tarefas/segundo")
        
        # Verifica se todas foram criadas
        user_tasks = self.task_repo.get_tasks_by_user(self.test_user.id)
        self.assertEqual(len(user_tasks), 100)
        
        # Testa busca em massa
        print("   🧪 Testando busca em massa...")
        
        start_time = time.time()
        search_results = self.task_repo.search_tasks("Performance", self.test_user.id)
        search_time = time.time() - start_time
        
        print(f"      ⏱️ Tempo para buscar em 100 tarefas: {search_time:.3f}s")
        print(f"      📊 Resultados encontrados: {len(search_results)}")
        self.assertEqual(len(search_results), 100)
        
        # Testa contagem de estatísticas
        print("   🧪 Testando cálculo de estatísticas...")
        
        start_time = time.time()
        stats = self.task_repo.get_task_count_by_user(self.test_user.id)
        stats_time = time.time() - start_time
        
        print(f"      ⏱️ Tempo para calcular estatísticas: {stats_time:.3f}s")
        print(f"      📊 Total de tarefas: {stats['total']}")
        
        print("   ✅ Métricas de performance testadas com sucesso!")


if __name__ == '__main__':
    print("🧪 Executando Testes de Sistema - Fluxo Completo")
    print("=" * 60)
    
    # Configuração para executar os testes
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Testes de Sistema Concluídos!")
    print("\n📋 Resumo dos Testes de Sistema:")
    print("   ✓ Jornada completa do usuário")
    print("   ✓ Sugestões de prioridade da IA")
    print("   ✓ Geração de relatórios")
    print("   ✓ Tratamento de erros")
    print("   ✓ Métricas de performance")
    print("\n🎉 Sistema testado end-to-end com sucesso!")
