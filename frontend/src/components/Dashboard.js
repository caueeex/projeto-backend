import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { toast } from 'react-toastify';
import { reportService } from '../services/reportService';
import { aiService } from '../services/aiService';

const Dashboard = ({ user }) => {
  const [dashboardData, setDashboardData] = useState(null);
  const [aiInsights, setAiInsights] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      
      // Carrega dados do dashboard e insights da IA em paralelo
      const [dashboard, insights] = await Promise.all([
        reportService.getDashboardData(),
        aiService.getInsights()
      ]);
      
      setDashboardData(dashboard);
      setAiInsights(insights);
    } catch (error) {
      toast.error('Erro ao carregar dados do dashboard: ' + error.message);
    } finally {
      setLoading(false);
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
      <div className="row">
        <div className="col-12">
          <h1 className="mb-4">
            👋 Olá, {user.name || user.username}!
          </h1>
          <p className="text-muted mb-4">
            Bem-vindo ao seu painel de controle inteligente
          </p>
        </div>
      </div>

      {/* Resumo das Tarefas */}
      {dashboardData && (
        <div className="row mb-4">
          <div className="col-md-3 mb-3">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-primary">{dashboardData.summary.total_tasks}</h3>
                <p className="card-text">Total de Tarefas</p>
              </div>
            </div>
          </div>
          <div className="col-md-3 mb-3">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-success">{dashboardData.summary.completed_tasks}</h3>
                <p className="card-text">Concluídas</p>
              </div>
            </div>
          </div>
          <div className="col-md-3 mb-3">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-warning">{dashboardData.summary.pending_tasks}</h3>
                <p className="card-text">Pendentes</p>
              </div>
            </div>
          </div>
          <div className="col-md-3 mb-3">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-danger">{dashboardData.summary.overdue_tasks}</h3>
                <p className="card-text">Atrasadas</p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Taxa de Conclusão */}
      {dashboardData && (
        <div className="row mb-4">
          <div className="col-md-6">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Taxa de Conclusão</h5>
                <div className="progress mb-2" style={{ height: '20px' }}>
                  <div
                    className="progress-bar bg-success"
                    role="progressbar"
                    style={{ width: `${dashboardData.summary.completion_rate}%` }}
                  >
                    {dashboardData.summary.completion_rate}%
                  </div>
                </div>
                <p className="small text-muted">
                  {dashboardData.summary.completed_tasks} de {dashboardData.summary.total_tasks} tarefas concluídas
                </p>
              </div>
            </div>
          </div>
          <div className="col-md-6">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Produtividade Esta Semana</h5>
                <div className="row text-center">
                  <div className="col-6">
                    <h4 className="text-primary">{dashboardData.productivity.tasks_this_week}</h4>
                    <p className="small">Criadas</p>
                  </div>
                  <div className="col-6">
                    <h4 className="text-success">{dashboardData.productivity.completed_this_week}</h4>
                    <p className="small">Concluídas</p>
                  </div>
                </div>
                {dashboardData.productivity.most_productive_day && (
                  <p className="small text-muted mt-2">
                    Dia mais produtivo: {dashboardData.productivity.most_productive_day}
                  </p>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Insights da IA */}
      {aiInsights && (
        <div className="row mb-4">
          <div className="col-12">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">
                  🤖 Insights da Inteligência Artificial
                </h5>
                <div className="row">
                  <div className="col-md-4">
                    <div className="text-center">
                      <h3 className="text-info">{aiInsights.productivity_score}%</h3>
                      <p className="small">Pontuação de Produtividade</p>
                    </div>
                  </div>
                  <div className="col-md-4">
                    <div className="text-center">
                      <h3 className="text-warning">{aiInsights.efficiency_trend}</h3>
                      <p className="small">Tendência de Eficiência</p>
                    </div>
                  </div>
                  <div className="col-md-4">
                    <div className="text-center">
                      <h3 className="text-primary">{aiInsights.workload_status}</h3>
                      <p className="small">Status da Carga</p>
                    </div>
                  </div>
                </div>
                
                {aiInsights.key_insights && (
                  <div className="mt-3">
                    <h6>Principais Insights:</h6>
                    <ul className="list-unstyled">
                      {aiInsights.key_insights.map((insight, index) => (
                        <li key={index} className="mb-1">
                          <i className="fas fa-lightbulb text-warning me-2"></i>
                          {insight}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Alertas */}
      {dashboardData && dashboardData.alerts.overdue_count > 0 && (
        <div className="row mb-4">
          <div className="col-12">
            <div className="alert alert-danger">
              <h5 className="alert-heading">⚠️ Atenção!</h5>
              <p>
                Você tem <strong>{dashboardData.alerts.overdue_count}</strong> tarefa(s) atrasada(s).
                Atraso médio: <strong>{dashboardData.alerts.average_delay} dias</strong>
              </p>
              <Link to="/tasks" className="btn btn-outline-danger btn-sm">
                Ver Tarefas Atrasadas
              </Link>
            </div>
          </div>
        </div>
      )}

      {/* Ações Rápidas */}
      <div className="row">
        <div className="col-12">
          <div className="card">
            <div className="card-body">
              <h5 className="card-title">Ações Rápidas</h5>
              <div className="row">
                <div className="col-md-3 mb-2">
                  <Link to="/tasks/new" className="btn btn-primary w-100">
                    ➕ Nova Tarefa
                  </Link>
                </div>
                <div className="col-md-3 mb-2">
                  <Link to="/tasks" className="btn btn-outline-primary w-100">
                    📝 Ver Tarefas
                  </Link>
                </div>
                <div className="col-md-3 mb-2">
                  <Link to="/reports" className="btn btn-outline-success w-100">
                    📊 Relatórios
                  </Link>
                </div>
                <div className="col-md-3 mb-2">
                  <Link to="/ai-insights" className="btn btn-outline-info w-100">
                    🤖 IA Insights
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
