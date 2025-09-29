import api from './api';

const TASK_SERVICE_URL = 'http://localhost:5002';

export const taskService = {
  // Criar nova tarefa
  async createTask(taskData) {
    try {
      const response = await api.post(`${TASK_SERVICE_URL}/tasks`, taskData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao criar tarefa');
    }
  },

  // Listar tarefas do usuário
  async getTasks(filters = {}) {
    try {
      const params = new URLSearchParams();
      Object.keys(filters).forEach(key => {
        if (filters[key] !== null && filters[key] !== '') {
          params.append(key, filters[key]);
        }
      });
      
      const response = await api.get(`${TASK_SERVICE_URL}/tasks?${params.toString()}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao buscar tarefas');
    }
  },

  // Obter tarefa específica
  async getTask(taskId) {
    try {
      const response = await api.get(`${TASK_SERVICE_URL}/tasks/${taskId}`);
      return response.data.task;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao buscar tarefa');
    }
  },

  // Atualizar tarefa
  async updateTask(taskId, taskData) {
    try {
      const response = await api.put(`${TASK_SERVICE_URL}/tasks/${taskId}`, taskData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao atualizar tarefa');
    }
  },

  // Deletar tarefa
  async deleteTask(taskId) {
    try {
      const response = await api.delete(`${TASK_SERVICE_URL}/tasks/${taskId}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao deletar tarefa');
    }
  },

  // Iniciar tarefa
  async startTask(taskId) {
    try {
      const response = await api.post(`${TASK_SERVICE_URL}/tasks/${taskId}/start`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao iniciar tarefa');
    }
  },

  // Completar tarefa
  async completeTask(taskId) {
    try {
      const response = await api.post(`${TASK_SERVICE_URL}/tasks/${taskId}/complete`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao completar tarefa');
    }
  },

  // Cancelar tarefa
  async cancelTask(taskId) {
    try {
      const response = await api.post(`${TASK_SERVICE_URL}/tasks/${taskId}/cancel`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao cancelar tarefa');
    }
  },

  // Adicionar tag à tarefa
  async addTag(taskId, tag) {
    try {
      const response = await api.post(`${TASK_SERVICE_URL}/tasks/${taskId}/tags`, { tag });
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao adicionar tag');
    }
  },

  // Remover tag da tarefa
  async removeTag(taskId, tag) {
    try {
      const response = await api.delete(`${TASK_SERVICE_URL}/tasks/${taskId}/tags/${tag}`);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao remover tag');
    }
  },

  // Obter estatísticas das tarefas
  async getTaskStats() {
    try {
      const response = await api.get(`${TASK_SERVICE_URL}/tasks/stats`);
      return response.data.stats;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter estatísticas');
    }
  }
};
