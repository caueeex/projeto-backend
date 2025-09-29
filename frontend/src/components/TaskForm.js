import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { toast } from 'react-toastify';
import { taskService } from '../services/taskService';
import { aiService } from '../services/aiService';

const TaskForm = ({ user }) => {
  const { id } = useParams();
  const navigate = useNavigate();
  const isEdit = Boolean(id);

  const [formData, setFormData] = useState({
    title: '',
    description: '',
    due_date: '',
    priority: 'medium',
    estimated_hours: '',
    tags: ''
  });
  const [loading, setLoading] = useState(false);
  const [aiSuggestion, setAiSuggestion] = useState(null);
  const [showAISuggestion, setShowAISuggestion] = useState(false);

  useEffect(() => {
    if (isEdit) {
      loadTask();
    }
  }, [id]);

  const loadTask = async () => {
    try {
      setLoading(true);
      const task = await taskService.getTask(id);
      setFormData({
        title: task.title,
        description: task.description,
        due_date: task.due_date ? task.due_date.split('T')[0] + 'T' + task.due_date.split('T')[1].substring(0, 5) : '',
        priority: task.priority,
        estimated_hours: task.estimated_hours || '',
        tags: task.tags ? task.tags.join(', ') : ''
      });
    } catch (error) {
      toast.error('Erro ao carregar tarefa: ' + error.message);
      navigate('/tasks');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const getAISuggestion = async () => {
    try {
      setLoading(true);
      const suggestion = await aiService.classifyPriority({
        title: formData.title,
        description: formData.description,
        due_date: formData.due_date,
        estimated_hours: formData.estimated_hours ? parseFloat(formData.estimated_hours) : null,
        tags: formData.tags ? formData.tags.split(',').map(tag => tag.trim()) : []
      });
      
      setAiSuggestion(suggestion);
      setShowAISuggestion(true);
    } catch (error) {
      toast.error('Erro ao obter sugestão da IA: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const applyAISuggestion = () => {
    if (aiSuggestion) {
      setFormData({
        ...formData,
        priority: aiSuggestion.suggested_priority
      });
      setShowAISuggestion(false);
      toast.success('Sugestão da IA aplicada!');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const taskData = {
        ...formData,
        estimated_hours: formData.estimated_hours ? parseFloat(formData.estimated_hours) : null,
        tags: formData.tags ? formData.tags.split(',').map(tag => tag.trim()).filter(tag => tag) : []
      };

      if (isEdit) {
        await taskService.updateTask(id, taskData);
        toast.success('Tarefa atualizada com sucesso!');
      } else {
        await taskService.createTask(taskData);
        toast.success('Tarefa criada com sucesso!');
      }

      navigate('/tasks');
    } catch (error) {
      toast.error('Erro ao salvar tarefa: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading && isEdit) {
    return (
      <div className="d-flex justify-content-center align-items-center" style={{ height: '50vh' }}>
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="container-fluid p-4">
      <div className="row justify-content-center">
        <div className="col-md-8">
          <div className="card">
            <div className="card-body">
              <h2 className="card-title mb-4">
                {isEdit ? '✏️ Editar Tarefa' : '➕ Nova Tarefa'}
              </h2>

              <form onSubmit={handleSubmit}>
                <div className="form-group mb-3">
                  <label htmlFor="title" className="form-label">
                    Título *
                  </label>
                  <input
                    type="text"
                    className="form-control"
                    id="title"
                    name="title"
                    value={formData.title}
                    onChange={handleChange}
                    required
                    placeholder="Digite o título da tarefa"
                  />
                </div>

                <div className="form-group mb-3">
                  <label htmlFor="description" className="form-label">
                    Descrição
                  </label>
                  <textarea
                    className="form-control"
                    id="description"
                    name="description"
                    value={formData.description}
                    onChange={handleChange}
                    rows="3"
                    placeholder="Descreva a tarefa em detalhes"
                  />
                </div>

                <div className="row">
                  <div className="col-md-6">
                    <div className="form-group mb-3">
                      <label htmlFor="due_date" className="form-label">
                        Data de Vencimento
                      </label>
                      <input
                        type="datetime-local"
                        className="form-control"
                        id="due_date"
                        name="due_date"
                        value={formData.due_date}
                        onChange={handleChange}
                      />
                    </div>
                  </div>
                  <div className="col-md-6">
                    <div className="form-group mb-3">
                      <label htmlFor="priority" className="form-label">
                        Prioridade
                      </label>
                      <div className="d-flex gap-2">
                        <select
                          className="form-control"
                          id="priority"
                          name="priority"
                          value={formData.priority}
                          onChange={handleChange}
                        >
                          <option value="low">Baixa</option>
                          <option value="medium">Média</option>
                          <option value="high">Alta</option>
                          <option value="urgent">Urgente</option>
                        </select>
                        <button
                          type="button"
                          className="btn btn-outline-info"
                          onClick={getAISuggestion}
                          disabled={!formData.title || loading}
                          title="Obter sugestão da IA"
                        >
                          🤖 IA
                        </button>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="row">
                  <div className="col-md-6">
                    <div className="form-group mb-3">
                      <label htmlFor="estimated_hours" className="form-label">
                        Horas Estimadas
                      </label>
                      <input
                        type="number"
                        className="form-control"
                        id="estimated_hours"
                        name="estimated_hours"
                        value={formData.estimated_hours}
                        onChange={handleChange}
                        min="0"
                        step="0.5"
                        placeholder="Ex: 2.5"
                      />
                    </div>
                  </div>
                  <div className="col-md-6">
                    <div className="form-group mb-3">
                      <label htmlFor="tags" className="form-label">
                        Tags
                      </label>
                      <input
                        type="text"
                        className="form-control"
                        id="tags"
                        name="tags"
                        value={formData.tags}
                        onChange={handleChange}
                        placeholder="Ex: trabalho, urgente, projeto"
                      />
                      <small className="form-text text-muted">
                        Separe as tags por vírgula
                      </small>
                    </div>
                  </div>
                </div>

                {/* Sugestão da IA */}
                {showAISuggestion && aiSuggestion && (
                  <div className="alert alert-info">
                    <h6>🤖 Sugestão da Inteligência Artificial</h6>
                    <p>
                      <strong>Prioridade sugerida:</strong> {aiSuggestion.suggested_priority}
                    </p>
                    <p>
                      <strong>Confiança:</strong> {(aiSuggestion.confidence * 100).toFixed(1)}%
                    </p>
                    <p>
                      <strong>Motivo:</strong> {aiSuggestion.reasoning}
                    </p>
                    <div className="d-flex gap-2">
                      <button
                        type="button"
                        className="btn btn-sm btn-primary"
                        onClick={applyAISuggestion}
                      >
                        Aplicar Sugestão
                      </button>
                      <button
                        type="button"
                        className="btn btn-sm btn-outline-secondary"
                        onClick={() => setShowAISuggestion(false)}
                      >
                        Fechar
                      </button>
                    </div>
                  </div>
                )}

                <div className="d-flex gap-2">
                  <button
                    type="submit"
                    className="btn btn-primary"
                    disabled={loading}
                  >
                    {loading ? 'Salvando...' : (isEdit ? 'Atualizar' : 'Criar')}
                  </button>
                  <button
                    type="button"
                    className="btn btn-outline-secondary"
                    onClick={() => navigate('/tasks')}
                  >
                    Cancelar
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TaskForm;
