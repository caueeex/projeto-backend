import React, { useState, useEffect } from 'react';
import { toast } from 'react-toastify';
import { reportService } from '../services/reportService';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';

// Registra os componentes do Chart.js
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const Reports = ({ user }) => {
  const [reportData, setReportData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    loadReportData();
  }, []);

  const loadReportData = async () => {
    try {
      setLoading(true);
      const data = await reportService.getComprehensiveReport();
      setReportData(data);
    } catch (error) {
      toast.error('Erro ao carregar relatórios: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  const exportPDF = async () => {
    try {
      const response = await reportService.exportPDF();
      toast.success('Relatório PDF gerado com sucesso!');
      // Em um cenário real, aqui seria feito o download do arquivo
      console.log('PDF URL:', response.download_url);
    } catch (error) {
      toast.error('Erro ao exportar PDF: ' + error.message);
    }
  };

  const exportCSV = async () => {
    try {
      const response = await reportService.exportCSV();
      toast.success('Dados CSV gerados com sucesso!');
      // Em um cenário real, aqui seria feito o download do arquivo
      console.log('CSV URL:', response.download_url);
    } catch (error) {
      toast.error('Erro ao exportar CSV: ' + error.message);
    }
  };

  if (loading) {
    return (
      <div className="d-flex justify-content-center align-items-center" style={{ height: '50vh' }}>
        <div className="spinner"></div>
      </div>
    );
  }

  if (!reportData) {
    return (
      <div className="container-fluid p-4">
        <div className="alert alert-danger">
          Erro ao carregar dados do relatório
        </div>
      </div>
    );
  }

  const { task_statistics, productivity_metrics, charts, overdue_analysis } = reportData;

  // Configuração do gráfico de conclusão
  const completionChartData = {
    labels: charts.completion_distribution.labels,
    datasets: [
      {
        data: charts.completion_distribution.data,
        backgroundColor: charts.completion_distribution.colors,
        borderWidth: 1,
      },
    ],
  };

  // Configuração do gráfico de prioridades
  const priorityChartData = {
    labels: charts.priority_distribution.labels,
    datasets: [
      {
        data: charts.priority_distribution.data,
        backgroundColor: charts.priority_distribution.colors,
        borderWidth: 1,
      },
    ],
  };

  // Configuração do gráfico semanal
  const weeklyChartData = {
    labels: charts.weekly_productivity.labels,
    datasets: charts.weekly_productivity.datasets,
  };

  const chartOptions = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top',
      },
    },
  };

  return (
    <div className="container-fluid p-4">
      <div className="row mb-4">
        <div className="col-12">
          <div className="d-flex justify-content-between align-items-center">
            <h1>📊 Relatórios e Estatísticas</h1>
            <div className="d-flex gap-2">
              <button className="btn btn-outline-primary" onClick={exportPDF}>
                📄 Exportar PDF
              </button>
              <button className="btn btn-outline-success" onClick={exportCSV}>
                📊 Exportar CSV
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
                📈 Visão Geral
              </button>
            </li>
            <li className="nav-item">
              <button
                className={`nav-link ${activeTab === 'productivity' ? 'active' : ''}`}
                onClick={() => setActiveTab('productivity')}
              >
                🚀 Produtividade
              </button>
            </li>
            <li className="nav-item">
              <button
                className={`nav-link ${activeTab === 'overdue' ? 'active' : ''}`}
                onClick={() => setActiveTab('overdue')}
              >
                ⚠️ Atrasos
              </button>
            </li>
          </ul>
        </div>
      </div>

      {/* Aba Visão Geral */}
      {activeTab === 'overview' && (
        <div className="row">
          {/* Estatísticas Principais */}
          <div className="col-md-3 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-primary">{task_statistics.total_tasks}</h3>
                <p className="card-text">Total de Tarefas</p>
              </div>
            </div>
          </div>
          <div className="col-md-3 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-success">{task_statistics.completed_tasks}</h3>
                <p className="card-text">Concluídas</p>
              </div>
            </div>
          </div>
          <div className="col-md-3 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-warning">{task_statistics.pending_tasks}</h3>
                <p className="card-text">Pendentes</p>
              </div>
            </div>
          </div>
          <div className="col-md-3 mb-4">
            <div className="card text-center">
              <div className="card-body">
                <h3 className="text-danger">{task_statistics.overdue_tasks}</h3>
                <p className="card-text">Atrasadas</p>
              </div>
            </div>
          </div>

          {/* Taxa de Conclusão */}
          <div className="col-md-6 mb-4">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Taxa de Conclusão</h5>
                <div className="progress mb-2" style={{ height: '30px' }}>
                  <div
                    className="progress-bar bg-success"
                    role="progressbar"
                    style={{ width: `${task_statistics.completion_rate}%` }}
                  >
                    {task_statistics.completion_rate}%
                  </div>
                </div>
                <p className="small text-muted">
                  {task_statistics.completed_tasks} de {task_statistics.total_tasks} tarefas concluídas
                </p>
              </div>
            </div>
          </div>

          {/* Tempo Médio de Conclusão */}
          <div className="col-md-6 mb-4">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Tempo Médio de Conclusão</h5>
                <h3 className="text-info">
                  {task_statistics.average_completion_time || 'N/A'}h
                </h3>
                <p className="small text-muted">
                  Por tarefa concluída
                </p>
              </div>
            </div>
          </div>

          {/* Gráficos */}
          <div className="col-md-6 mb-4">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Distribuição por Status</h5>
                <Doughnut data={completionChartData} options={chartOptions} />
              </div>
            </div>
          </div>

          <div className="col-md-6 mb-4">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Distribuição por Prioridade</h5>
                <Doughnut data={priorityChartData} options={chartOptions} />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Aba Produtividade */}
      {activeTab === 'productivity' && (
        <div className="row">
          <div className="col-md-6 mb-4">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Métricas de Produtividade</h5>
                <div className="row text-center">
                  <div className="col-6">
                    <h4 className="text-primary">{productivity_metrics.total_created}</h4>
                    <p className="small">Tarefas Criadas</p>
                  </div>
                  <div className="col-6">
                    <h4 className="text-success">{productivity_metrics.total_completed}</h4>
                    <p className="small">Tarefas Concluídas</p>
                  </div>
                </div>
                <div className="row text-center mt-3">
                  <div className="col-6">
                    <h4 className="text-info">{productivity_metrics.completion_rate}%</h4>
                    <p className="small">Taxa de Conclusão</p>
                  </div>
                  <div className="col-6">
                    <h4 className="text-warning">
                      {productivity_metrics.average_duration || 'N/A'}h
                    </h4>
                    <p className="small">Duração Média</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="col-md-6 mb-4">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Produtividade Semanal</h5>
                <Bar data={weeklyChartData} options={chartOptions} />
              </div>
            </div>
          </div>

          <div className="col-12 mb-4">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Insights de Produtividade</h5>
                <div className="row">
                  <div className="col-md-4">
                    <div className="text-center">
                      <h6>Dia Mais Produtivo</h6>
                      <p className="text-primary">
                        {productivity_metrics.most_productive_day || 'N/A'}
                      </p>
                    </div>
                  </div>
                  <div className="col-md-4">
                    <div className="text-center">
                      <h6>Esta Semana - Criadas</h6>
                      <p className="text-info">
                        {productivity_metrics.this_week_created}
                      </p>
                    </div>
                  </div>
                  <div className="col-md-4">
                    <div className="text-center">
                      <h6>Esta Semana - Concluídas</h6>
                      <p className="text-success">
                        {productivity_metrics.this_week_completed}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Aba Atrasos */}
      {activeTab === 'overdue' && (
        <div className="row">
          <div className="col-12 mb-4">
            <div className="card">
              <div className="card-body">
                <h5 className="card-title">Análise de Tarefas Atrasadas</h5>
                <div className="row text-center">
                  <div className="col-md-4">
                    <h3 className="text-danger">{overdue_analysis.total_overdue}</h3>
                    <p className="small">Total Atrasadas</p>
                  </div>
                  <div className="col-md-4">
                    <h3 className="text-warning">{overdue_analysis.average_delay_days}</h3>
                    <p className="small">Atraso Médio (dias)</p>
                  </div>
                  <div className="col-md-4">
                    <h3 className="text-info">
                      {overdue_analysis.overdue_by_priority.urgent + overdue_analysis.overdue_by_priority.high}
                    </h3>
                    <p className="small">Alta Prioridade</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {overdue_analysis.overdue_tasks.length > 0 && (
            <div className="col-12">
              <div className="card">
                <div className="card-body">
                  <h5 className="card-title">Tarefas Atrasadas</h5>
                  <div className="table-responsive">
                    <table className="table table-striped">
                      <thead>
                        <tr>
                          <th>Título</th>
                          <th>Prioridade</th>
                          <th>Prazo</th>
                          <th>Dias Atrasado</th>
                        </tr>
                      </thead>
                      <tbody>
                        {overdue_analysis.overdue_tasks.map((task) => (
                          <tr key={task.id}>
                            <td>{task.title}</td>
                            <td>
                              <span className={`badge priority-${task.priority}`}>
                                {task.priority}
                              </span>
                            </td>
                            <td>{new Date(task.due_date).toLocaleDateString('pt-BR')}</td>
                            <td>
                              <span className="text-danger">
                                {task.days_overdue} dias
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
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

export default Reports;
