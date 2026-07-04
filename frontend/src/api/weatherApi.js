import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
});

export const searchWeather = (city) => api.post('/weather/search/', { city });

export const getReport = (reportId) => api.get(`/weather/report/${reportId}/`);

export const getTaskStatus = (reportId) => api.get(`/tasks/status/${reportId}/`);

export const getHistory = () => api.get('/weather/history/');

export const getReports = () => api.get('/weather/reports/');

export default api;
