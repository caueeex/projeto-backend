import api from './api';

const AI_SERVICE_URL = 'http://localhost:5004';

export const aiService = {
  // Classificar prioridade de uma tarefa
  async classifyPriority(taskData) {
    try {
      const response = await api.post(`${AI_SERVICE_URL}/ai/classify-priority`, taskData);
      return response.data.suggestion;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro na classificação de prioridade');
    }
  },

  // Sugerir prioridades para todas as tarefas
  async suggestPriorities() {
    try {
      const response = await api.get(`${AI_SERVICE_URL}/ai/suggest-priorities`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter sugestões de prioridade');
    }
  },

  // Obter análise de carga de trabalho
  async getWorkloadAnalysis() {
    try {
      const response = await api.get(`${AI_SERVICE_URL}/ai/workload-analysis`);
      return response.data.workload;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro na análise de carga de trabalho');
    }
  },

  // Obter recomendações inteligentes
  async getRecommendations() {
    try {
      const response = await api.get(`${AI_SERVICE_URL}/ai/recommendations`);
      return response.data.recommendations;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter recomendações');
    }
  },

  // Otimizar agenda de tarefas
  async optimizeSchedule(scheduleData) {
    try {
      const response = await api.post(`${AI_SERVICE_URL}/ai/optimize-schedule`, scheduleData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro na otimização da agenda');
    }
  },

  // Prever tempo de conclusão
  async predictCompletionTime(taskData) {
    try {
      const response = await api.post(`${AI_SERVICE_URL}/ai/predict-completion`, taskData);
      return response.data.prediction;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro na predição de tempo');
    }
  },

  // Obter insights da IA
  async getInsights() {
    try {
      const response = await api.get(`${AI_SERVICE_URL}/ai/insights`);
      return response.data.insights;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter insights');
    }
  }
};
