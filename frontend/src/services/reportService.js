import api from './api';

const REPORT_SERVICE_URL = 'http://localhost:5003';

export const reportService = {
  // Obter estatísticas básicas
  async getStats() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/stats`);
      return response.data.stats;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter estatísticas');
    }
  },

  // Obter métricas de produtividade
  async getProductivityMetrics() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/productivity`);
      return response.data.productivity;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter métricas de produtividade');
    }
  },

  // Obter dados do gráfico de conclusão
  async getCompletionChart() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/charts/completion`);
      return response.data.chart;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter dados do gráfico');
    }
  },

  // Obter dados do gráfico de prioridades
  async getPriorityChart() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/charts/priority`);
      return response.data.chart;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter dados do gráfico');
    }
  },

  // Obter dados do gráfico semanal
  async getWeeklyChart() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/charts/weekly`);
      return response.data.chart;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter dados do gráfico');
    }
  },

  // Obter análise de tarefas atrasadas
  async getOverdueAnalysis() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/overdue`);
      return response.data.overdue_analysis;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter análise de atrasos');
    }
  },

  // Obter relatório completo
  async getComprehensiveReport() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/comprehensive`);
      return response.data.report;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter relatório completo');
    }
  },

  // Obter dados do dashboard
  async getDashboardData() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/dashboard`);
      return response.data.dashboard;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter dados do dashboard');
    }
  },

  // Exportar relatório em PDF
  async exportPDF() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/export/pdf`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao exportar PDF');
    }
  },

  // Exportar dados em CSV
  async exportCSV() {
    try {
      const response = await api.get(`${REPORT_SERVICE_URL}/reports/export/csv`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao exportar CSV');
    }
  }
};
