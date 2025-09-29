# Sistema de Gerenciamento de Tarefas Inteligente

## 🎯 Visão Geral
Sistema completo de gerenciamento de tarefas com módulo de Inteligência Artificial para sugestão de prioridades, desenvolvido com arquitetura de microsserviços.

## 🏗️ Arquitetura
- **Backend**: Python com Flask
- **Frontend**: React
- **IA**: Scikit-learn para classificação de prioridades
- **Arquitetura**: Microsserviços independentes

## 📁 Estrutura do Projeto
```
projeto-backend/
├── services/
│   ├── user_service/          # Serviço de Usuários
│   ├── task_service/          # Serviço de Tarefas
│   ├── report_service/        # Serviço de Relatórios
│   └── ai_service/           # Serviço de IA
├── frontend/                 # Interface React
├── tests/                    # Testes automatizados
├── docs/                     # Documentação
└── docker-compose.yml        # Orquestração dos serviços
```

## 🚀 Como Executar
1. Instalar dependências: `pip install -r requirements.txt`
2. Executar serviços: `python -m services.user_service.app`
3. Acessar frontend: `cd frontend && npm start`

## 🧪 Testes
- **Unitários**: `pytest tests/unit/`
- **Integração**: `pytest tests/integration/`
- **Sistema**: `pytest tests/system/`
- **Carga**: `pytest tests/load/`
