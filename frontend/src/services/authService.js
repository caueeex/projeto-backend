import api from './api';

const AUTH_SERVICE_URL = 'http://localhost:5001';

export const authService = {
  // Login do usuário
  async login(username, password) {
    try {
      const response = await api.post(`${AUTH_SERVICE_URL}/users/login`, {
        username,
        password
      });
      
      return {
        user: response.data.user,
        token: response.data.access_token
      };
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro no login');
    }
  },

  // Registro de novo usuário
  async register(userData) {
    try {
      const response = await api.post(`${AUTH_SERVICE_URL}/users/register`, userData);
      return response.data;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro no registro');
    }
  },

  // Obter perfil do usuário
  async getProfile() {
    try {
      const response = await api.get(`${AUTH_SERVICE_URL}/users/profile`);
      return response.data.user;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao obter perfil');
    }
  },

  // Atualizar perfil do usuário
  async updateProfile(userData) {
    try {
      const response = await api.put(`${AUTH_SERVICE_URL}/users/profile`, userData);
      return response.data.user;
    } catch (error) {
      throw new Error(error.response?.data?.error || 'Erro ao atualizar perfil');
    }
  },

  // Logout
  logout() {
    localStorage.removeItem('token');
  }
};
