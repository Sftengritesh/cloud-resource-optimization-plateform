import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL 
  ? `${import.meta.env.VITE_API_URL}/api` 
  : '/api';

const client = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

export const api = {
  getDashboard: async () => {
    const res = await client.get('/dashboard');
    return res.data;
  },

  getBenchmarkRealTrace: async () => {
    const res = await client.get('/benchmark/real-trace');
    return res.data;
  },

  getBenchmarkSynthetic: async () => {
    const res = await client.get('/benchmark/synthetic');
    return res.data;
  },

  getMarginSensitivity: async () => {
    const res = await client.get('/benchmark/sensitivity');
    return res.data;
  },

  getUsage: async (params = {}) => {
    const res = await client.get('/usage', { params });
    return res.data;
  },

  getMLMetrics: async () => {
    const res = await client.get('/ml/metrics');
    return res.data;
  },

  predictWorkload: async (data) => {
    const res = await client.post('/ml/predict', data);
    return res.data;
  },

  optimizeResources: async (data) => {
    const res = await client.post('/optimize', data);
    return res.data;
  },

  optimizeScenario: async (scenarioType, safetyMargin = 0.15) => {
    const res = await client.post('/optimize/scenario', {
      scenario_type: scenarioType,
      safety_margin: safetyMargin,
    });
    return res.data;
  },

  getResources: async () => {
    const res = await client.get('/resources');
    return res.data;
  },

  getRecommendations: async () => {
    const res = await client.get('/recommendations');
    return res.data;
  },

  regenerateData: async () => {
    const res = await client.post('/generate-data');
    return res.data;
  },

  getResearchDocs: async () => {
    const res = await client.get('/research');
    return res.data;
  },
};

export default api;
