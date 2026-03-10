/**
 * Centralized Axios instance with:
 *  - Automatic JWT Bearer token injection from localStorage
 *  - 401 response interceptor → clears token and redirects to /login
 */
import axios from 'axios';

const api = axios.create({
    baseURL: '/api/v1',
});

// ─── Request Interceptor ─────────────────────────────────────────────────────
// Attach the JWT token (if present) to every outgoing request automatically.
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

// ─── Response Interceptor ────────────────────────────────────────────────────
// If the server returns 401 (token expired / invalid), clear the stale token
// and redirect the user to the login page so they can re-authenticate.
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Clear stale token on 401 but do not force a redirect (login removed)
            localStorage.removeItem('token');
            console.warn('API returned 401 — token removed.');
        }
        return Promise.reject(error);
    }
);

export default api;
