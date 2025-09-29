import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { toast } from 'react-toastify';
import { taskService } from '../services/taskService';
import { format, parseISO } from 'date-fns';
import { ptBR } from 'date-fns/locale';

const TaskList = ({ user }) => {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    status: '',
    priority: '',
    search: ''
  });

  useEffect(() => {
    loadTasks();
  }, [filters]);

  const loadTasks = async () => {
    try {
      setLoading(true);
      const response = await taskService.getTasks(filters);
      setTasks(response.tasks);
    } catch (error) {
      toast.error('Erro ao carregar tarefas: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (taskId, newStatus) => {
    try {
      let response;
      switch (newStatus) {
        case 'in_progress':
          response = await taskService.startTask(taskId);
          break;
        case 'completed':
          response = await taskService.completeTask(taskId);
          break;
        case 'cancelled':
          response = await taskService.cancelTask(taskId);
          break;
        default:
          return;
      }
      
      toast.success(response.message);
      loadTasks();
    } catch (error) {
      toast.error('Erro ao atualizar status: ' + error.message);
    }
  };

  const handleDelete = async (taskId) => {
    if (window.confirm('Tem certeza que deseja deletar esta tarefa?')) {
      try {
        await taskService.deleteTask(taskId);
        toast.success('Tarefa deletada com sucesso');
        loadTasks();
      } catch (error) {
        toast.error('Erro ao deletar tarefa: ' + error.message);
      }
    }
  };

  const getPriorityClass = (priority) => {
    return `priority-${priority}`;
  };

  const getStatusClass = (status) => {
    return `status-${status}`;
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Sem prazo';
    return format(parseISO(dateString), 'dd/MM/yyyy HH:mm', { locale: ptBR });
  };

  const isOverdue = (dueDate, status) => {
    if (!dueDate || status === 'completed' || status === 'cancelled') return false;
    return new Date(dueDate) < new Date();
  };

  if (loading) {
    return (
      <div className="d-flex justify-content-center align-items-center" style={{ height: '50vh' }}>
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="container-fluid p-4">
      <div className="row mb-4">
        <div className="col-12">
          <div className="d-flex justify-content-between align-items-center">
            <h1>📝 Minhas Tarefas</h1>
            <Link to="/tasks/new" className="btn btn-primary">
              ➕ Nova Tarefa
            </Link>
          </div>
        </div>
      </div>

      {/* Filtros */}
      <div className="row mb-4">
        <div className="col-12">
          <div className="card">
            <div className="card-body">
              <div className="row">
                <div className="col-md-3 mb-2">
                  <select
                    className="form-control"
                    value={filters.status}
                    onChange={(e) => setFilters({ ...filters, status: e.target.value })}
                  >
                    <option value="">Todos os Status</option>
                    <option value="pending">Pendente</option>
                    <option value="in_progress">Em Progresso</option>
                    <option value="completed">Concluída</option>
                    <option value="cancelled">Cancelada</option>
                  </select>
                </div>
                <div className="col-md-3 mb-2">
                  <select
                    className="form-control"
                    value={filters.priority}
                    onChange={(e) => setFilters({ ...filters, priority: e.target.value })}
                  >
                    <option value="">Todas as Prioridades</option>
                    <option value="low">Baixa</option>
                    <option value="medium">Média</option>
                    <option value="high">Alta</option>
                    <option value="urgent">Urgente</option>
                  </select>
                </div>
                <div className="col-md-4 mb-2">
                  <input
                    type="text"
                    className="form-control"
                    placeholder="Buscar tarefas..."
                    value={filters.search}
                    onChange={(e) => setFilters({ ...filters, search: e.target.value })}
                  />
                </div>
                <div className="col-md-2 mb-2">
                  <button
                    className="btn btn-outline-secondary w-100"
                    onClick={() => setFilters({ status: '', priority: '', search: '' })}
                  >
                    Limpar
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Lista de Tarefas */}
      <div className="row">
        {tasks.length === 0 ? (
          <div className="col-12">
            <div className="card text-center">
              <div className="card-body">
                <h5>Nenhuma tarefa encontrada</h5>
                <p className="text-muted">
                  {filters.status || filters.priority || filters.search
                    ? 'Tente ajustar os filtros ou'
                    : 'Que tal criar sua primeira tarefa?'}
                </p>
                <Link to="/tasks/new" className="btn btn-primary">
                  ➕ Nova Tarefa
                </Link>
              </div>
            </div>
          </div>
        ) : (
          tasks.map((task) => (
            <div key={task.id} className="col-md-6 col-lg-4 mb-3">
              <div className={`card ${isOverdue(task.due_date, task.status) ? 'border-danger' : ''}`}>
                <div className="card-body">
                  <div className="d-flex justify-content-between align-items-start mb-2">
                    <h6 className="card-title mb-0">{task.title}</h6>
                    <div className="dropdown">
                      <button
                        className="btn btn-sm btn-outline-secondary"
                        type="button"
                        data-bs-toggle="dropdown"
                      >
                        ⋮
                      </button>
                      <ul className="dropdown-menu">
                        <li>
                          <Link
                            className="dropdown-item"
                            to={`/tasks/${task.id}/edit`}
                          >
                            ✏️ Editar
                          </Link>
                        </li>
                        <li>
                          <button
                            className="dropdown-item text-danger"
                            onClick={() => handleDelete(task.id)}
                          >
                            🗑️ Deletar
                          </button>
                        </li>
                      </ul>
                    </div>
                  </div>

                  <p className="card-text small text-muted mb-2">
                    {task.description || 'Sem descrição'}
                  </p>

                  <div className="mb-2">
                    <span className={`badge ${getPriorityClass(task.priority)} me-1`}>
                      {task.priority}
                    </span>
                    <span className={`badge ${getStatusClass(task.status)}`}>
                      {task.status}
                    </span>
                  </div>

                  {task.due_date && (
                    <p className="small mb-2">
                      <strong>Prazo:</strong>{' '}
                      <span className={isOverdue(task.due_date, task.status) ? 'text-danger' : ''}>
                        {formatDate(task.due_date)}
                      </span>
                    </p>
                  )}

                  {task.tags && task.tags.length > 0 && (
                    <div className="mb-2">
                      {task.tags.map((tag, index) => (
                        <span key={index} className="badge bg-light text-dark me-1">
                          #{tag}
                        </span>
                      ))}
                    </div>
                  )}

                  <div className="d-flex gap-1">
                    {task.status === 'pending' && (
                      <button
                        className="btn btn-sm btn-success"
                        onClick={() => handleStatusChange(task.id, 'in_progress')}
                      >
                        ▶️ Iniciar
                      </button>
                    )}
                    {task.status === 'in_progress' && (
                      <button
                        className="btn btn-sm btn-primary"
                        onClick={() => handleStatusChange(task.id, 'completed')}
                      >
                        ✅ Concluir
                      </button>
                    )}
                    {task.status !== 'completed' && task.status !== 'cancelled' && (
                      <button
                        className="btn btn-sm btn-warning"
                        onClick={() => handleStatusChange(task.id, 'cancelled')}
                      >
                        ❌ Cancelar
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default TaskList;
