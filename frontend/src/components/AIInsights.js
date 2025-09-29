import React, { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import { aiService } from '../services/aiService';

const AIInsights = ({ user }) => {
  const [insights, setInsights] = useState(null);
  const [workload, setWorkload] = useState(null);
  const [recommendations, setRecommendations] = useState(null);
  const [prioritySuggestions, setPrioritySuggestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    loadAIInsights();
  }, []);

  const loadAIInsights = async () => {
    try {
      setLoading(true);
      
      // Carrega todos os dados da IA em paralelo
      const [insightsData, workloadData, recommendationsData, suggestionsData] = await Promise.all([
        aiService.getInsights(),
        aiService.getWorkloadAnalysis(),
        aiService.getRecommendations(),
        aiService.suggestPriorities()
      ]);
      
      setInsights(insightsData);
      setWorkload(workloadData);
      setRecommendations(recommendationsData);
      setPrioritySuggestions(suggestionsData.suggestions || []);
    } catch (error) {
      toast.error('Erro ao carregar insights da IA: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const optimizeSchedule = async () => {
    try {
      const availableHours = prompt('Quantas horas você tem disponíveis hoje?', '8');
      if (!availableHours) return;
      
      const result = await aiService.optimizeSchedule({
        available_hours: parseFloat(availableHours),
        focus_periods: ['morning', 'afternoon']
      });
      
      toast.success(`Agenda otimizada! ${result.total_scheduled_hours}h de tarefas programadas.`);
      console.log('Agenda otimizada:', result);
    } catch (error) {
      toast.error('Erro ao otimizar agenda: ' + error.message);
    }
  };

  const predictCompletion = async () => {
    const title = prompt('Digite o título da tarefa para prever o tempo de conclusão:');
    if (!title) return;
    
    try {
      const prediction = await aiService.predictCompletionTime({
        title,
        description: '',
        estimated_hours: 1,
        priority: 'medium'
      });
      
      toast.success(`Tempo previsto: ${prediction.predicted_hours}h (${(prediction.confidence * 100).toFixed(1)}% de confiança)`);
      console.log('Predição:', prediction);
    } catch (error) {
      toast.error('Erro na predição: ' + error.message);
    }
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
            <h1>🤖 Insights da Inteligência Artificial</h1>
            <div className="d-flex gap-2">
              <button className="btn btn-outline-primary" onClick={optimizeSchedule}>
                📅 Otimizar Agenda
              </button>
              <button className="btn btn-outline-info" onClick={predictCompletion}>
                🔮 Prever Tempo
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Navegação por abas */}
      <div className="row mb-4">
        <div className="col-12">
          <ul className="nav nav-tabs">
            <li className="nav-item">
              <button
                className={`nav-link ${activeTab === 'overview' ? 'active' : ''}`}
                onClick={() => setActiveTab('overview')}
              >
                📊 Visão Geral
              </button>
            </li>
            <li className="nav-item">
              <button
                className={`nav-link ${activeTab === 'workload' ? 'active' : ''}`}
                onClick={() => setActiveTab('workload')}
              >
                ⚖️ Carga de Trabalho
              </button>
            </li>
            <li className="nav-item">
              <button
                className={`nav-link ${activeTab === 'priorities' ? 'active' : ''}`}
                onClick={() => setActiveTab('priorities')}
              >
                🎯 Prioridades
              </button>
            </li>
            <li className="nav-item">
              <button
                className={`nav-link ${activeTab === 'recommendations' ? 'active' : ''}`}
                onClick={() => setActiveTab('recommendations')}
              >
                💡 Recomendações
              </button>
            </li>
          </ul>
        </div>
      </div>

      {/* Aba Visão Geral */}
      {activeTab === 'overview' && insights && (
        <div className="row">
          <div className="col-md-4 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-info">{insights.productivity_score}%</h3>
                <p className="card-text">Pontuação de Produtividade</p>
                <div className="progress">
                  <div
                    className="progress-bar bg-info"
                    role="progressbar"
                    style={{ width: `${insights.productivity_score}%` }}
                  />
                </div>
              </div>
            </div>
          </div>
          <div className="col-md-4 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-warning">{insights.efficiency_trend}</h3>
                <p className="card-text">Tendência de Eficiência</p>
              </div>
            </div>
          </div>
          <div className="col-md-4 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-primary">{insights.workload_status}</h3>
                <p className="card-text">Status da Carga</p>
              </div>
            </div>
          </div>

          <div className="col-12 mb-4">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Principais Insights</h5>
                <ul className="list-unstyled">
                  {insights.key_insights.map((insight, index) => (
                    <li key={index} className="mb-2">
                      <i className="fas fa-lightbulb text-warning me-2"></i>
                      {insight}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>

          <div className="col-12">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Confiança da IA</h5>
                <div className="progress mb-2" style={{ height: '25px' }}>
                  <div
                    className="progress-bar bg-success"
                    role="progressbar"
                    style={{ width: `${insights.ai_confidence * 100}%` }}
                  >
                    {(insights.ai_confidence * 100).toFixed(1)}%
                  </div>
                </div>
                <p className="small text-muted">
                  Nível de confiança da IA nas análises e recomendações
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Aba Carga de Trabalho */}
      {activeTab === 'workload' && workload && (
        <div className="row">
          <div className="col-md-3 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-primary">{workload.total_pending_tasks}</h3>
                <p className="card-text">Tarefas Pendentes</p>
              </div>
            </div>
          </div>
          <div className="col-md-3 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-danger">{workload.overdue_tasks}</h3>
                <p className="card-text">Atrasadas</p>
              </div>
            </div>
          </div>
          <div className="col-md-3 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-warning">{workload.high_priority_tasks}</h3>
                <p className="card-text">Alta Prioridade</p>
              </div>
            </div>
          </div>
          <div className="col-md-3 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-info">{workload.average_completion_time}h</h3>
                <p className="card-text">Tempo Médio</p>
              </div>
            </div>
          </div>

          <div className="col-12">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Análise de Carga de Trabalho</h5>
                <div className="row">
                  <div className="col-md-6">
                    <h6>Score de Carga de Trabalho</h6>
                    <div className="progress mb-3">
                      <div
                        className={`progress-bar ${workload.workload_score > 0.7 ? 'bg-danger' : workload.workload_score > 0.4 ? 'bg-warning' : 'bg-success'}`}
                        role="progressbar"
                        style={{ width: `${workload.workload_score * 100}%` }}
                      >
                        {(workload.workload_score * 100).toFixed(1)}%
                      </div>
                    </div>
                    <p className="small text-muted">
                      {workload.workload_score > 0.7 
                        ? 'Carga alta - considere delegar tarefas'
                        : workload.workload_score > 0.4 
                        ? 'Carga moderada - mantenha o ritmo'
                        : 'Carga baixa - você está bem organizado'
                      }
                    </p>
                  </div>
                  <div className="col-md-6">
                    <h6>Recomendações</h6>
                    <ul className="list-unstyled">
                      <li className="mb-1">
                        <i className="fas fa-check text-success me-2"></i>
                        Foque em tarefas de alta prioridade
                      </li>
                      <li className="mb-1">
                        <i className="fas fa-check text-success me-2"></i>
                        Quebre tarefas grandes em subtarefas
                      </li>
                      <li className="mb-1">
                        <i className="fas fa-check text-success me-2"></i>
                        Use a otimização de agenda da IA
                      </li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Aba Prioridades */}
      {activeTab === 'priorities' && (
        <div className="row">
          <div className="col-12">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Sugestões de Prioridade da IA</h5>
                <p className="text-muted">
                  A IA analisou suas tarefas e sugeriu as seguintes prioridades:
                </p>
                
                {prioritySuggestions.length === 0 ? (
                  <div className="alert alert-info">
                    Nenhuma sugestão de prioridade disponível no momento.
                  </div>
                ) : (
                  <div className="table-responsive">
                    <table className="table table-striped">
                      <thead>
                        <tr>
                          <th>Tarefa</th>
                          <th>Prioridade Atual</th>
                          <th>Prioridade Sugerida</th>
                          <th>Confiança</th>
                          <th>Motivo</th>
                        </tr>
                      </thead>
                      <tbody>
                        {prioritySuggestions.map((suggestion, index) => (
                          <tr key={index}>
                            <td>Tarefa {suggestion.task_id.substring(0, 8)}...</td>
                            <td>
                              <span className="badge priority-medium">Média</span>
                            </td>
                            <td>
                              <span className={`badge priority-${suggestion.suggested_priority}`}>
                                {suggestion.suggested_priority}
                              </span>
                            </td>
                            <td>
                              <span className="badge bg-info">
                                {(suggestion.confidence * 100).toFixed(1)}%
                              </span>
                            </td>
                            <td>
                              <small>{suggestion.reasoning}</small>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Aba Recomendações */}
      {activeTab === 'recommendations' && recommendations && (
        <div className="row">
          <div className="col-12">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Recomendações Inteligentes</h5>
                <p className="text-muted">
                  Baseado na análise da sua produtividade e padrões de trabalho:
                </p>
                
                {recommendations.recommendations && recommendations.recommendations.length > 0 ? (
                  recommendations.recommendations.map((rec, index) => (
                    <div key={index} className={`alert alert-${rec.type === 'urgent' ? 'danger' : rec.type === 'workload' ? 'warning' : 'info'}`}>
                      <h6 className="alert-heading">{rec.title}</h6>
                      <p>{rec.message}</p>
                      <hr />
                      <p className="mb-0">
                        <strong>Ação sugerida:</strong> {rec.action}
                      </p>
                    </div>
                  ))
                ) : (
                  <div className="alert alert-success">
                    <h6 className="alert-heading">Parabéns! 🎉</h6>
                    <p>Você está gerenciando suas tarefas de forma excelente. Continue assim!</p>
                  </div>
                )}
              </div>
            </div>
          </div>

          {recommendations.priority_suggestions && recommendations.priority_suggestions.length > 0 && (
            <div className="col-12 mt-4">
              <div className="card">
                <div className="card-body">
                  <h5 className="card-title">Sugestões de Prioridade</h5>
                  <div className="row">
                    {recommendations.priority_suggestions.slice(0, 3).map((suggestion, index) => (
                      <div key={index} className="col-md-4 mb-3">
                        <div className="card border-primary">
                          <div className="card-body">
                            <h6 className="card-title">
                              Prioridade: {suggestion.suggested_priority}
                            </h6>
                            <p className="small text-muted">{suggestion.reasoning}</p>
                            <div className="d-flex justify-content-between">
                              <span className="badge bg-info">
                                {(suggestion.confidence * 100).toFixed(1)}% confiança
                              </span>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default AIInsights;
