# Backend com MySQL - Sistema de Gerenciamento de Tarefas Inteligente

## 🗄️ Integração com phpMyAdmin (XAMPP)

Este backend utiliza MySQL como banco de dados e foi configurado para integração com o phpMyAdmin do XAMPP.

## 📋 Pré-requisitos

1. **XAMPP** instalado e rodando
2. **Python 3.8+** instalado
3. **MySQL** ativo no XAMPP

## 🚀 Instalação e Configuração

### 1. Iniciar XAMPP
```bash
# Inicie o XAMPP Control Panel
# Ative os serviços:
# - Apache (opcional, para phpMyAdmin)
# - MySQL (obrigatório)
```

### 2. Acessar phpMyAdmin
- Abra o navegador e acesse: `http://localhost/phpmyadmin`
- Ou acesse: `http://127.0.0.1/phpmyadmin`

### 3. Instalar Dependências Python
```bash
cd backend
pip install -r requirements.txt
```

### 4. Configurar Variáveis de Ambiente
```bash
# Copie o arquivo de exemplo
cp env_example.txt .env

# Edite o arquivo .env com suas configurações
# Para XAMPP padrão, mantenha:
# DB_HOST=localhost
# DB_PORT=3306
# DB_USER=root
# DB_PASSWORD=
```

### 5. Executar o Backend
```bash
python app.py
```

## 🗃️ Estrutura do Banco de Dados

O sistema criará automaticamente as seguintes tabelas no banco `todo_inteligente`:

### Tabela `users`
```sql
CREATE TABLE users (
    id VARCHAR(32) PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP NULL
);
```

### Tabela `tasks`
```sql
CREATE TABLE tasks (
    id VARCHAR(32) PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    user_id VARCHAR(32) NOT NULL,
    status ENUM('pending', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    priority ENUM('low', 'medium', 'high', 'urgent') DEFAULT 'medium',
    due_date TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,
    estimated_hours DECIMAL(5,2) NULL,
    actual_hours DECIMAL(5,2) NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### Tabela `task_tags`
```sql
CREATE TABLE task_tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_id VARCHAR(32) NOT NULL,
    tag VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    UNIQUE KEY unique_task_tag (task_id, tag)
);
```

### Tabela `system_logs`
```sql
CREATE TABLE system_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    level ENUM('INFO', 'WARNING', 'ERROR') DEFAULT 'INFO',
    message TEXT NOT NULL,
    user_id VARCHAR(32) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);
```

### Tabela `user_statistics`
```sql
CREATE TABLE user_statistics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(32) NOT NULL,
    date DATE NOT NULL,
    tasks_created INT DEFAULT 0,
    tasks_completed INT DEFAULT 0,
    tasks_cancelled INT DEFAULT 0,
    total_hours_worked DECIMAL(8,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_date (user_id, date)
);
```

## 🔗 Endpoints da API

### Autenticação
- `POST /users/register` - Registrar usuário
- `POST /users/login` - Login
- `GET /users/profile` - Perfil do usuário

### Tarefas
- `POST /tasks` - Criar tarefa
- `GET /tasks` - Listar tarefas
- `GET /tasks/<id>` - Obter tarefa
- `PUT /tasks/<id>` - Atualizar tarefa
- `POST /tasks/<id>/start` - Iniciar tarefa
- `POST /tasks/<id>/complete` - Completar tarefa
- `DELETE /tasks/<id>` - Deletar tarefa

### Estatísticas
- `GET /stats` - Estatísticas do usuário

### Administração
- `GET /admin/users` - Listar todos os usuários
- `GET /admin/database/info` - Informações do banco

### Sistema
- `GET /health` - Status do serviço

## 👤 Usuário Administrador

O sistema cria automaticamente um usuário administrador:
- **Username**: `admin`
- **Email**: `admin@sistema.com`
- **Senha**: `admin123`

## 📊 Visualização no phpMyAdmin

### 1. Acessar phpMyAdmin
- URL: `http://localhost/phpmyadmin`
- Usuário: `root`
- Senha: (vazio para XAMPP padrão)

### 2. Selecionar Banco
- Clique em `todo_inteligente` no painel esquerdo

### 3. Visualizar Dados
- **Tabela `users`**: Lista todos os usuários cadastrados
- **Tabela `tasks`**: Lista todas as tarefas criadas
- **Tabela `task_tags`**: Tags associadas às tarefas
- **Tabela `system_logs`**: Logs do sistema
- **Tabela `user_statistics`**: Estatísticas de produtividade

### 4. Consultas Úteis

#### Usuários mais ativos
```sql
SELECT u.username, COUNT(t.id) as total_tasks
FROM users u
LEFT JOIN tasks t ON u.id = t.user_id
GROUP BY u.id, u.username
ORDER BY total_tasks DESC;
```

#### Tarefas por status
```sql
SELECT status, COUNT(*) as count
FROM tasks
GROUP BY status;
```

#### Tarefas atrasadas
```sql
SELECT t.title, u.username, t.due_date
FROM tasks t
JOIN users u ON t.user_id = u.id
WHERE t.due_date < NOW() 
AND t.status NOT IN ('completed', 'cancelled')
ORDER BY t.due_date;
```

#### Produtividade por usuário
```sql
SELECT 
    u.username,
    COUNT(t.id) as total_tasks,
    SUM(CASE WHEN t.status = 'completed' THEN 1 ELSE 0 END) as completed,
    ROUND(SUM(CASE WHEN t.status = 'completed' THEN 1 ELSE 0 END) / COUNT(t.id) * 100, 2) as completion_rate
FROM users u
LEFT JOIN tasks t ON u.id = t.user_id
GROUP BY u.id, u.username
ORDER BY completion_rate DESC;
```

## 🔧 Configurações Avançadas

### Personalizar Conexão MySQL
Edite o arquivo `.env`:
```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=todo_inteligente
DB_USER=root
DB_PASSWORD=sua_senha
```

### Backup do Banco
```bash
# Via phpMyAdmin: Exportar > SQL
# Via linha de comando:
mysqldump -u root -p todo_inteligente > backup.sql
```

### Restaurar Backup
```bash
mysql -u root -p todo_inteligente < backup.sql
```

## 🐛 Solução de Problemas

### Erro de Conexão
1. Verifique se o MySQL está rodando no XAMPP
2. Confirme as credenciais no arquivo `.env`
3. Teste a conexão no phpMyAdmin

### Tabelas Não Criadas
1. Verifique se o usuário tem permissões para criar tabelas
2. Execute manualmente as queries SQL no phpMyAdmin
3. Verifique os logs de erro do Python

### Performance
1. Adicione índices nas colunas mais consultadas
2. Configure o MySQL para otimização
3. Monitore o uso de memória

## 📈 Monitoramento

### Logs do Sistema
- Acesse a tabela `system_logs` no phpMyAdmin
- Filtre por nível: INFO, WARNING, ERROR

### Estatísticas de Uso
- Acesse a tabela `user_statistics` no phpMyAdmin
- Visualize métricas de produtividade por usuário

### Performance do Banco
- Use o phpMyAdmin > Status > Processos
- Monitore consultas lentas
- Verifique uso de memória

## 🚀 Próximos Passos

1. **Configurar Backup Automático**
2. **Implementar Índices Adicionais**
3. **Configurar Replicação MySQL**
4. **Implementar Cache Redis**
5. **Adicionar Monitoramento Avançado**

O backend está pronto para uso com persistência completa no MySQL e integração total com o phpMyAdmin!


