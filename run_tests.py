#!/usr/bin/env python3
"""
Script Principal para Execução de Testes
Sistema de Gerenciamento de Tarefas Inteligente

Executa todos os níveis de testes:
- Unitários
- Integração  
- Sistema
- Carga
"""

import sys
import os
import unittest
import time
from datetime import datetime

# Adiciona o diretório raiz ao path
sys.path.append(os.path.dirname(__file__))

def run_test_suite(test_module, test_name):
    """Executa uma suíte de testes específica"""
    print(f"\n{'='*60}")
    print(f"🧪 Executando {test_name}")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    # Carrega e executa os testes
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(test_module)
    
    runner = unittest.TextTestRunner(
        verbosity=2,
        stream=sys.stdout,
        descriptions=True,
        failfast=False
    )
    
    result = runner.run(suite)
    
    end_time = time.time()
    duration = end_time - start_time
    
    # Relatório de resultados
    print(f"\n📊 Resultados de {test_name}:")
    print(f"   Tempo de execução: {duration:.2f}s")
    print(f"   Testes executados: {result.testsRun}")
    print(f"   Sucessos: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"   Falhas: {len(result.failures)}")
    print(f"   Erros: {len(result.errors)}")
    
    if result.failures:
        print(f"\n❌ Falhas encontradas:")
        for test, traceback in result.failures:
            print(f"   - {test}: {traceback.split('AssertionError: ')[-1].split('\\n')[0]}")
    
    if result.errors:
        print(f"\n💥 Erros encontrados:")
        for test, traceback in result.errors:
            print(f"   - {test}: {traceback.split('\\n')[-2]}")
    
    return result

def main():
    """Função principal para execução de todos os testes"""
    print("🚀 SISTEMA DE GERENCIAMENTO DE TAREFAS INTELIGENTE")
    print("🧪 EXECUÇÃO COMPLETA DE TESTES")
    print("=" * 70)
    print(f"📅 Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("=" * 70)
    
    # Lista de suítes de testes para executar
    test_suites = [
        {
            'module': 'tests.unit.test_user_models',
            'name': 'Testes Unitários - Modelos de Usuário'
        },
        {
            'module': 'tests.unit.test_task_models', 
            'name': 'Testes Unitários - Modelos de Tarefa'
        },
        {
            'module': 'tests.integration.test_user_task_integration',
            'name': 'Testes de Integração - Usuário e Tarefas'
        },
        {
            'module': 'tests.system.test_complete_workflow',
            'name': 'Testes de Sistema - Fluxo Completo'
        },
        {
            'module': 'tests.load.test_load_performance',
            'name': 'Testes de Carga - Performance do Sistema'
        }
    ]
    
    # Estatísticas gerais
    total_start_time = time.time()
    total_tests = 0
    total_failures = 0
    total_errors = 0
    results = []
    
    # Executa cada suíte de testes
    for suite_info in test_suites:
        try:
            # Importa o módulo de teste
            module = __import__(suite_info['module'], fromlist=[''])
            
            # Executa os testes
            result = run_test_suite(module, suite_info['name'])
            
            # Acumula estatísticas
            total_tests += result.testsRun
            total_failures += len(result.failures)
            total_errors += len(result.errors)
            
            results.append({
                'name': suite_info['name'],
                'tests': result.testsRun,
                'failures': len(result.failures),
                'errors': len(result.errors),
                'success': len(result.failures) == 0 and len(result.errors) == 0
            })
            
        except ImportError as e:
            print(f"❌ Erro ao importar {suite_info['module']}: {e}")
            results.append({
                'name': suite_info['name'],
                'tests': 0,
                'failures': 0,
                'errors': 1,
                'success': False
            })
        except Exception as e:
            print(f"💥 Erro inesperado em {suite_info['name']}: {e}")
            results.append({
                'name': suite_info['name'],
                'tests': 0,
                'failures': 0,
                'errors': 1,
                'success': False
            })
    
    total_end_time = time.time()
    total_duration = total_end_time - total_start_time
    
    # Relatório final
    print(f"\n{'='*70}")
    print("📋 RELATÓRIO FINAL DE TESTES")
    print(f"{'='*70}")
    
    print(f"\n⏱️ Estatísticas Gerais:")
    print(f"   Tempo total de execução: {total_duration:.2f}s")
    print(f"   Total de testes executados: {total_tests}")
    print(f"   Total de falhas: {total_failures}")
    print(f"   Total de erros: {total_errors}")
    print(f"   Taxa de sucesso: {((total_tests - total_failures - total_errors) / total_tests * 100):.1f}%")
    
    print(f"\n📊 Resumo por Suíte:")
    for result in results:
        status = "✅ PASSOU" if result['success'] else "❌ FALHOU"
        print(f"   {result['name']}: {status}")
        print(f"      Testes: {result['tests']}, Falhas: {result['failures']}, Erros: {result['errors']}")
    
    # Resultado final
    if total_failures == 0 and total_errors == 0:
        print(f"\n🎉 TODOS OS TESTES PASSARAM COM SUCESSO!")
        print(f"   O sistema está funcionando corretamente em todos os níveis.")
        return 0
    else:
        print(f"\n⚠️ ALGUNS TESTES FALHARAM!")
        print(f"   Verifique os detalhes acima para identificar problemas.")
        return 1

def run_specific_test_level(level):
    """Executa apenas um nível específico de testes"""
    test_modules = {
        'unit': [
            'tests.unit.test_user_models',
            'tests.unit.test_task_models'
        ],
        'integration': [
            'tests.integration.test_user_task_integration'
        ],
        'system': [
            'tests.system.test_complete_workflow'
        ],
        'load': [
            'tests.load.test_load_performance'
        ]
    }
    
    if level not in test_modules:
        print(f"❌ Nível de teste inválido: {level}")
        print(f"   Níveis disponíveis: {', '.join(test_modules.keys())}")
        return 1
    
    print(f"🧪 Executando apenas testes de {level.upper()}")
    print("=" * 50)
    
    total_tests = 0
    total_failures = 0
    total_errors = 0
    
    for module_name in test_modules[level]:
        try:
            module = __import__(module_name, fromlist=[''])
            result = run_test_suite(module, f"Testes de {level.title()}")
            
            total_tests += result.testsRun
            total_failures += len(result.failures)
            total_errors += len(result.errors)
            
        except Exception as e:
            print(f"❌ Erro ao executar {module_name}: {e}")
    
    print(f"\n📊 Resultado dos Testes de {level.upper()}:")
    print(f"   Testes: {total_tests}, Falhas: {total_failures}, Erros: {total_errors}")
    
    return 0 if total_failures == 0 and total_errors == 0 else 1

if __name__ == '__main__':
    if len(sys.argv) > 1:
        # Executa nível específico de testes
        level = sys.argv[1].lower()
        exit_code = run_specific_test_level(level)
    else:
        # Executa todos os testes
        exit_code = main()
    
    sys.exit(exit_code)
