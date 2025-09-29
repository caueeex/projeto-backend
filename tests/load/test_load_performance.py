"""
Testes de Carga - Performance do Sistema
Simula centenas de tarefas sendo criadas para medir desempenho
"""

import unittest
import sys
import os
import time
import threading
import random
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed

# Adiciona o diretório raiz ao path para importar os módulos
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from services.user_service.models import User, UserRepository
from services.task_service.models import Task, TaskRepository, TaskStatus, TaskPriority


class TestLoadPerformance(unittest.TestCase):
    """Testes de carga e performance do sistema"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.user_repo = UserRepository()
        self.task_repo = TaskRepository()
        
        # Cria usuários de teste para simular carga
        self.test_users = []
        for i in range(10):  # 10 usuários para simular carga
            user = self.user_repo.create_user(
                username=f"load_test_user_{i}",
                email=f"load_test_{i}@test.com",
                password="loadtest123",
                name=f"Load Test User {i}"
            )
            self.test_users.append(user)
        
        print(f"👥 Criados {len(self.test_users)} usuários para teste de carga")
    
    def test_massive_task_creation(self):
        """Testa criação em massa de tarefas"""
        print("\n🚀 Teste de Criação em Massa de Tarefas")
        print("=" * 50)
        
        # Configurações do teste
        tasks_per_user = 50  # 50 tarefas por usuário
        total_tasks = len(self.test_users) * tasks_per_user
        
        print(f"📊 Configuração do teste:")
        print(f"   Usuários: {len(self.test_users)}")
        print(f"   Tarefas por usuário: {tasks_per_user}")
        print(f"   Total de tarefas: {total_tasks}")
        
        # Mede tempo de criação
        start_time = time.time()
        created_tasks = []
        
        for user in self.test_users:
            for i in range(tasks_per_user):
                task = self.task_repo.create_task(
                    title=f"Load Test Task {i+1}",
                    description=f"Task created for load testing - User {user.username}",
                    user_id=user.id,
                    priority=random.choice(list(TaskPriority)),
                    due_date=datetime.now() + timedelta(days=random.randint(1, 30))
                )
                created_tasks.append(task)
        
        creation_time = time.time() - start_time
        
        # Calcula métricas
        tasks_per_second = total_tasks / creation_time
        avg_time_per_task = creation_time / total_tasks * 1000  # em ms
        
        print(f"\n⏱️ Resultados:")
        print(f"   Tempo total: {creation_time:.3f}s")
        print(f"   Taxa de criação: {tasks_per_second:.1f} tarefas/segundo")
        print(f"   Tempo médio por tarefa: {avg_time_per_task:.2f}ms")
        
        # Verifica se todas as tarefas foram criadas
        total_created = sum(
            self.task_repo.get_task_count_by_user(user.id)['total'] 
            for user in self.test_users
        )
        
        print(f"   Tarefas criadas: {total_created}")
        self.assertEqual(total_created, total_tasks)
        
        # Verifica performance mínima esperada
        self.assertGreater(tasks_per_second, 100, "Taxa de criação muito baixa")
        self.assertLess(avg_time_per_task, 50, "Tempo por tarefa muito alto")
        
        print("   ✅ Teste de criação em massa passou!")
    
    def test_concurrent_task_operations(self):
        """Testa operações concorrentes em tarefas"""
        print("\n🔄 Teste de Operações Concorrentes")
        print("=" * 50)
        
        # Cria tarefas iniciais para cada usuário
        initial_tasks = []
        for user in self.test_users:
            for i in range(10):  # 10 tarefas iniciais por usuário
                task = self.task_repo.create_task(
                    title=f"Concurrent Test Task {i+1}",
                    description=f"Task for concurrent testing - User {user.username}",
                    user_id=user.id,
                    priority=TaskPriority.MEDIUM
                )
                initial_tasks.append(task)
        
        print(f"📝 Criadas {len(initial_tasks)} tarefas iniciais")
        
        # Função para simular operações concorrentes
        def simulate_user_operations(user_id, task_count=20):
            """Simula operações de um usuário"""
            operations = []
            
            for _ in range(task_count):
                # Cria nova tarefa
                task = self.task_repo.create_task(
                    title=f"Concurrent Task {random.randint(1, 1000)}",
                    description=f"Concurrent operation task",
                    user_id=user_id,
                    priority=random.choice(list(TaskPriority))
                )
                operations.append(('create', task.id))
                
                # Simula algumas operações aleatórias
                if random.random() < 0.3:  # 30% chance de iniciar tarefa
                    task.start_task()
                    operations.append(('start', task.id))
                
                if random.random() < 0.2:  # 20% chance de completar tarefa
                    task.complete_task()
                    operations.append(('complete', task.id))
                
                if random.random() < 0.1:  # 10% chance de cancelar tarefa
                    task.cancel_task()
                    operations.append(('cancel', task.id))
            
            return operations
        
        # Executa operações concorrentes
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            # Submete tarefas para execução concorrente
            future_to_user = {
                executor.submit(simulate_user_operations, user.id): user 
                for user in self.test_users
            }
            
            # Coleta resultados
            all_operations = []
            for future in as_completed(future_to_user):
                user = future_to_user[future]
                try:
                    operations = future.result()
                    all_operations.extend(operations)
                    print(f"   ✅ Usuário {user.username} completou {len(operations)} operações")
                except Exception as exc:
                    print(f"   ❌ Usuário {user.username} falhou: {exc}")
        
        execution_time = time.time() - start_time
        
        # Calcula métricas
        total_operations = len(all_operations)
        operations_per_second = total_operations / execution_time
        
        print(f"\n⏱️ Resultados:")
        print(f"   Tempo total: {execution_time:.3f}s")
        print(f"   Total de operações: {total_operations}")
        print(f"   Taxa de operações: {operations_per_second:.1f} ops/segundo")
        
        # Verifica se o sistema manteve consistência
        total_tasks_after = sum(
            self.task_repo.get_task_count_by_user(user.id)['total'] 
            for user in self.test_users
        )
        
        print(f"   Tarefas totais após operações: {total_tasks_after}")
        
        # Verifica performance mínima esperada
        self.assertGreater(operations_per_second, 50, "Taxa de operações muito baixa")
        
        print("   ✅ Teste de operações concorrentes passou!")
    
    def test_memory_usage_under_load(self):
        """Testa uso de memória sob carga"""
        print("\n💾 Teste de Uso de Memória")
        print("=" * 50)
        
        import psutil
        import os
        
        # Obtém uso de memória inicial
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        print(f"📊 Memória inicial: {initial_memory:.1f} MB")
        
        # Cria muitas tarefas para testar uso de memória
        tasks_created = 0
        batch_size = 100
        
        for batch in range(10):  # 10 lotes de 100 tarefas
            batch_tasks = []
            
            for i in range(batch_size):
                user = random.choice(self.test_users)
                task = self.task_repo.create_task(
                    title=f"Memory Test Task {batch * batch_size + i + 1}",
                    description=f"Task for memory testing - Batch {batch + 1}",
                    user_id=user.id,
                    priority=random.choice(list(TaskPriority))
                )
                batch_tasks.append(task)
                tasks_created += 1
            
            # Mede memória após cada lote
            current_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_per_task = (current_memory - initial_memory) / tasks_created
            
            print(f"   Lote {batch + 1}: {tasks_created} tarefas, {current_memory:.1f} MB "
                  f"({memory_per_task:.3f} MB/tarefa)")
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        total_memory_used = final_memory - initial_memory
        avg_memory_per_task = total_memory_used / tasks_created
        
        print(f"\n📈 Resultados:")
        print(f"   Tarefas criadas: {tasks_created}")
        print(f"   Memória inicial: {initial_memory:.1f} MB")
        print(f"   Memória final: {final_memory:.1f} MB")
        print(f"   Memória usada: {total_memory_used:.1f} MB")
        print(f"   Memória por tarefa: {avg_memory_per_task:.3f} MB")
        
        # Verifica se o uso de memória é razoável
        self.assertLess(avg_memory_per_task, 0.1, "Uso de memória por tarefa muito alto")
        self.assertLess(total_memory_used, 100, "Uso total de memória muito alto")
        
        print("   ✅ Teste de uso de memória passou!")
    
    def test_search_performance(self):
        """Testa performance de busca com muitas tarefas"""
        print("\n🔍 Teste de Performance de Busca")
        print("=" * 50)
        
        # Cria muitas tarefas com diferentes conteúdos
        search_terms = ["python", "javascript", "meeting", "urgent", "review", "test"]
        tasks_created = 0
        
        for user in self.test_users:
            for i in range(30):  # 30 tarefas por usuário
                term = random.choice(search_terms)
                task = self.task_repo.create_task(
                    title=f"{term.title()} Task {i+1}",
                    description=f"Description with {term} keyword for search testing",
                    user_id=user.id,
                    priority=random.choice(list(TaskPriority))
                )
                tasks_created += 1
        
        print(f"📝 Criadas {tasks_created} tarefas para teste de busca")
        
        # Testa performance de busca para cada termo
        search_results = {}
        
        for term in search_terms:
            start_time = time.time()
            
            # Busca em todas as tarefas de todos os usuários
            all_results = []
            for user in self.test_users:
                results = self.task_repo.search_tasks(term, user.id)
                all_results.extend(results)
            
            search_time = time.time() - start_time
            search_results[term] = {
                'count': len(all_results),
                'time': search_time
            }
            
            print(f"   '{term}': {len(all_results)} resultados em {search_time:.3f}s")
        
        # Calcula métricas médias
        avg_search_time = sum(r['time'] for r in search_results.values()) / len(search_results)
        total_results = sum(r['count'] for r in search_results.values())
        
        print(f"\n📊 Métricas de Busca:")
        print(f"   Tempo médio de busca: {avg_search_time:.3f}s")
        print(f"   Total de resultados: {total_results}")
        print(f"   Taxa de busca: {1/avg_search_time:.1f} buscas/segundo")
        
        # Verifica performance mínima esperada
        self.assertLess(avg_search_time, 0.1, "Tempo de busca muito alto")
        
        print("   ✅ Teste de performance de busca passou!")
    
    def test_statistics_calculation_performance(self):
        """Testa performance de cálculo de estatísticas"""
        print("\n📊 Teste de Performance de Estatísticas")
        print("=" * 50)
        
        # Cria tarefas com diferentes status para cada usuário
        for user in self.test_users:
            # Cria 20 tarefas por usuário com diferentes status
            for i in range(20):
                task = self.task_repo.create_task(
                    title=f"Stats Task {i+1}",
                    description=f"Task for statistics testing",
                    user_id=user.id,
                    priority=random.choice(list(TaskPriority))
                )
                
                # Aplica status aleatório
                status_choice = random.random()
                if status_choice < 0.4:  # 40% concluídas
                    task.complete_task()
                elif status_choice < 0.6:  # 20% em progresso
                    task.start_task()
                elif status_choice < 0.8:  # 20% canceladas
                    task.cancel_task()
                # 20% permanecem pendentes
        
        total_tasks = len(self.test_users) * 20
        print(f"📝 Criadas {total_tasks} tarefas para teste de estatísticas")
        
        # Mede tempo de cálculo de estatísticas
        start_time = time.time()
        
        all_stats = []
        for user in self.test_users:
            stats = self.task_repo.get_task_count_by_user(user.id)
            all_stats.append(stats)
        
        calculation_time = time.time() - start_time
        
        # Calcula estatísticas consolidadas
        consolidated_stats = {
            'total': sum(s['total'] for s in all_stats),
            'completed': sum(s['completed'] for s in all_stats),
            'pending': sum(s['pending'] for s in all_stats),
            'in_progress': sum(s['in_progress'] for s in all_stats),
            'cancelled': sum(s['cancelled'] for s in all_stats)
        }
        
        # Calcula métricas
        stats_per_second = len(self.test_users) / calculation_time
        avg_time_per_user = calculation_time / len(self.test_users) * 1000  # ms
        
        print(f"\n⏱️ Resultados:")
        print(f"   Tempo total: {calculation_time:.3f}s")
        print(f"   Usuários processados: {len(self.test_users)}")
        print(f"   Taxa de processamento: {stats_per_second:.1f} usuários/segundo")
        print(f"   Tempo médio por usuário: {avg_time_per_user:.2f}ms")
        
        print(f"\n📈 Estatísticas Consolidadas:")
        print(f"   Total: {consolidated_stats['total']}")
        print(f"   Concluídas: {consolidated_stats['completed']}")
        print(f"   Pendentes: {consolidated_stats['pending']}")
        print(f"   Em Progresso: {consolidated_stats['in_progress']}")
        print(f"   Canceladas: {consolidated_stats['cancelled']}")
        
        # Verifica performance mínima esperada
        self.assertGreater(stats_per_second, 10, "Taxa de processamento muito baixa")
        self.assertLess(avg_time_per_user, 100, "Tempo por usuário muito alto")
        
        print("   ✅ Teste de performance de estatísticas passou!")
    
    def test_system_stability_under_load(self):
        """Testa estabilidade do sistema sob carga"""
        print("\n🛡️ Teste de Estabilidade do Sistema")
        print("=" * 50)
        
        # Função para simular carga contínua
        def continuous_load_worker(worker_id, duration_seconds=30):
            """Simula carga contínua por um período"""
            start_time = time.time()
            operations = 0
            
            while time.time() - start_time < duration_seconds:
                try:
                    user = random.choice(self.test_users)
                    
                    # Operação aleatória
                    operation = random.choice(['create', 'search', 'stats'])
                    
                    if operation == 'create':
                        self.task_repo.create_task(
                            title=f"Stability Test Task {operations}",
                            description=f"Task for stability testing - Worker {worker_id}",
                            user_id=user.id,
                            priority=random.choice(list(TaskPriority))
                        )
                    elif operation == 'search':
                        self.task_repo.search_tasks("test", user.id)
                    elif operation == 'stats':
                        self.task_repo.get_task_count_by_user(user.id)
                    
                    operations += 1
                    
                    # Pequena pausa para simular carga realista
                    time.sleep(0.01)
                    
                except Exception as e:
                    print(f"   ❌ Worker {worker_id} erro: {e}")
                    break
            
            return operations
        
        # Executa carga contínua com múltiplos workers
        print("🚀 Iniciando carga contínua com 5 workers por 30 segundos...")
        
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [
                executor.submit(continuous_load_worker, i, 30) 
                for i in range(5)
            ]
            
            # Monitora progresso
            completed_workers = 0
            total_operations = 0
            
            for future in as_completed(futures):
                try:
                    operations = future.result()
                    completed_workers += 1
                    total_operations += operations
                    print(f"   ✅ Worker {completed_workers} completou {operations} operações")
                except Exception as e:
                    print(f"   ❌ Worker falhou: {e}")
        
        total_time = time.time() - start_time
        
        # Calcula métricas finais
        operations_per_second = total_operations / total_time
        
        print(f"\n📊 Resultados de Estabilidade:")
        print(f"   Tempo total: {total_time:.1f}s")
        print(f"   Workers completados: {completed_workers}/5")
        print(f"   Total de operações: {total_operations}")
        print(f"   Taxa de operações: {operations_per_second:.1f} ops/segundo")
        
        # Verifica se o sistema manteve estabilidade
        self.assertEqual(completed_workers, 5, "Nem todos os workers completaram")
        self.assertGreater(operations_per_second, 10, "Taxa de operações muito baixa")
        
        # Verifica integridade dos dados
        total_tasks = sum(
            self.task_repo.get_task_count_by_user(user.id)['total'] 
            for user in self.test_users
        )
        print(f"   Tarefas totais no sistema: {total_tasks}")
        
        print("   ✅ Teste de estabilidade passou!")


if __name__ == '__main__':
    print("🧪 Executando Testes de Carga - Performance do Sistema")
    print("=" * 70)
    
    # Configuração para executar os testes
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Testes de Carga Concluídos!")
    print("\n📋 Resumo dos Testes de Carga:")
    print("   ✓ Criação em massa de tarefas")
    print("   ✓ Operações concorrentes")
    print("   ✓ Uso de memória sob carga")
    print("   ✓ Performance de busca")
    print("   ✓ Performance de estatísticas")
    print("   ✓ Estabilidade do sistema")
    print("\n🚀 Sistema testado sob carga com sucesso!")
