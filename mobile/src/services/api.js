/**
 * API Service – Axios instance with interceptors.
 */

import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

const BASE_URL = process.env.EXPO_PUBLIC_API_URL || 'http://10.0.2.2:8000/api';

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// ── Request interceptor: attach token ────────────────────────────────────────
api.interceptors.request.use(
  async (config) => {
    const token = await AsyncStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// ── Response interceptor: auto-refresh token ─────────────────────────────────
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      try {
        const refresh = await AsyncStorage.getItem('refresh_token');
        const { data } = await axios.post(`${BASE_URL}/auth/refresh`, {
          refresh_token: refresh,
        });
        await AsyncStorage.setItem('access_token', data.access_token);
        original.headers.Authorization = `Bearer ${data.access_token}`;
        return api(original);
      } catch {
        await AsyncStorage.multiRemove(['access_token', 'refresh_token', 'user']);
      }
    }
    return Promise.reject(error);
  }
);

// ── Auth ─────────────────────────────────────────────────────────────────────
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  sendOTP: (phone) => api.post('/auth/send-otp', { phone }),
  verifyOTP: (phone, otp) => api.post('/auth/verify-otp', { phone, otp }),
  login: (phone, password) => api.post('/auth/login', { phone, password }),
  googleLogin: (data) => api.post('/auth/google', data),
  refresh: (refresh_token) => api.post('/auth/refresh', { refresh_token }),
  getMe: () => api.get('/auth/me'),
  updateProfile: (data) => api.put('/auth/me', data),
  logout: () => api.post('/auth/logout'),
};

// ── Donations ─────────────────────────────────────────────────────────────────
export const donationsAPI = {
  create: (data) => api.post('/donations', data),
  getAll: (params) => api.get('/donations', { params }),
  getById: (id) => api.get(`/donations/${id}`),
  updateStatus: (id, status, notes, pickupTime) =>
    api.put(`/donations/${id}/status`, { status, notes, pickup_time: pickupTime }),
  uploadBeforeProof: (id, formData) =>
    api.post(`/donations/${id}/proof/before`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  uploadAfterProof: (id, formData) =>
    api.post(`/donations/${id}/proof/after`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  generateQR: (id) => api.post(`/donations/${id}/generate-qr`),
  getTracking: (id) => api.get(`/donations/${id}/tracking`),
};

// ── NGOs ──────────────────────────────────────────────────────────────────────
export const ngosAPI = {
  register: (data) => api.post('/ngos/register', data),
  list: (params) => api.get('/ngos', { params }),
  getById: (id) => api.get(`/ngos/${id}`),
  getMy: () => api.get('/ngos/my'),
  createRequest: (data) => api.post('/ngos/my/requests', data),
  getRequests: () => api.get('/ngos/my/requests'),
  getDonations: (params) => api.get('/ngos/my/donations', { params }),
  getAnalytics: () => api.get('/ngos/my/analytics'),
};

// ── Matching ──────────────────────────────────────────────────────────────────
export const matchingAPI = {
  getMatches: (data) => api.post('/matching', data),
  getBestMatch: (data) => api.post('/matching/best', data),
};

// ── Emergency ─────────────────────────────────────────────────────────────────
export const emergencyAPI = {
  getAlerts: (lat, lng, radius) =>
    api.get('/emergency/alerts', { params: { lat, lng, radius_km: radius } }),
  getTypes: () => api.get('/emergency/types'),
  oneTapDonate: (ngoId, resourceType, lat, lng) =>
    api.post('/emergency/one-tap-donate', null, {
      params: { ngo_id: ngoId, resource_type: resourceType, lat, lng },
    }),
};

// ── Notifications ─────────────────────────────────────────────────────────────
export const notificationsAPI = {
  getAll: (unreadOnly) => api.get('/notifications', { params: { unread_only: unreadOnly } }),
  markRead: (id) => api.put(`/notifications/${id}/read`),
  markAllRead: () => api.put('/notifications/read-all'),
  getUnreadCount: () => api.get('/notifications/unread-count'),
};

// ── Blockchain ────────────────────────────────────────────────────────────────
export const blockchainAPI = {
  getRecord: (donationId) => api.get(`/blockchain/donation/${donationId}`),
  verify: (txHash) => api.get(`/blockchain/verify/${txHash}`),
};

// ── Analytics ─────────────────────────────────────────────────────────────────
export const analyticsAPI = {
  getSummary: () => api.get('/analytics/summary'),
  getMonthlyTrend: () => api.get('/analytics/monthly-trend'),
  getPlatformStats: () => api.get('/analytics/platform'),
};

// ── Admin ─────────────────────────────────────────────────────────────────────
export const adminAPI = {
  getDashboard: () => api.get('/admin/dashboard'),
  getPendingNGOs: () => api.get('/admin/ngos/pending'),
  verifyNGO: (id, status, reason) =>
    api.put(`/admin/ngos/${id}/verify`, { status, rejection_reason: reason }),
  getUsers: (role) => api.get('/admin/users', { params: { role } }),
  toggleUser: (id) => api.put(`/admin/users/${id}/toggle`),
  getDonations: (params) => api.get('/admin/donations', { params }),
  getFraudDetection: () => api.get('/admin/fraud-detection'),
  getAnalytics: () => api.get('/admin/analytics'),
};

export default api;
