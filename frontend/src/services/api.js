import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API_BASE = `${BACKEND_URL}/api`;

// Create axios instance
const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// API functions
export const authAPI = {
  login: (email, name) => api.post('/auth/login', { email, name }),
  register: (email, name) => api.post('/auth/register', { email, name }),
  getCurrentUser: () => api.get('/auth/me'),
};

export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats'),
  getAnalyticsChart: (days = 30) => api.get(`/dashboard/analytics/chart?days=${days}`),
  getAIInsights: () => api.get('/dashboard/ai-insights'),
  getQuickStats: () => api.get('/dashboard/quick-stats'),
};

export const contentAPI = {
  getContent: (params = {}) => {
    const queryString = new URLSearchParams(params).toString();
    return api.get(`/content?${queryString}`);
  },
  getContentById: (id) => api.get(`/content/${id}`),
  createContent: (data) => api.post('/content', data),
  updateContent: (id, data) => api.put(`/content/${id}`, data),
  deleteContent: (id) => api.delete(`/content/${id}`),
  analyzeContent: (id) => api.post(`/content/${id}/analyze`),
  getContentSuggestions: () => api.get('/content/suggestions/ai'),
  bulkUpdateContent: (ids, data) => api.post('/content/bulk-update', { content_ids: ids, ...data }),
};

export const planningAPI = {
  getPlanningItems: (params = {}) => {
    const queryString = new URLSearchParams(params).toString();
    return api.get(`/planning?${queryString}`);
  },
  createPlanningItem: (data) => api.post('/planning', data),
  updatePlanningItem: (id, data) => api.put(`/planning/${id}`, data),
  deletePlanningItem: (id) => api.delete(`/planning/${id}`),
  toggleCompletion: (id) => api.patch(`/planning/${id}/complete`),
  getCalendarData: (startDate, endDate) => api.get(`/planning/calendar?start_date=${startDate}&end_date=${endDate}`),
  getUpcomingItems: (days = 7) => api.get(`/planning/upcoming?days=${days}`),
};

export const notificationsAPI = {
  getNotifications: (params = {}) => {
    const queryString = new URLSearchParams(params).toString();
    return api.get(`/notifications?${queryString}`);
  },
  createNotification: (data) => api.post('/notifications', data),
  markAsRead: (id) => api.patch(`/notifications/${id}/read`),
  markAllAsRead: () => api.patch('/notifications/mark-all-read'),
  deleteNotification: (id) => api.delete(`/notifications/${id}`),
};

// Health check
export const healthCheck = () => api.get('/health');

export default api;