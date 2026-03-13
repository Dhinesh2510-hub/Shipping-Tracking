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
// 1. Clear stale token on 401
// 2. Retry failed requests (max 3 times) for transient errors
api.interceptors.response.use(
    (response) => response,
    async (error) => {
        const { config, response } = error;

        // Clear stale token on 401
        if (response?.status === 401) {
            localStorage.removeItem('token');
            console.warn('API returned 401 — token removed.');
            return Promise.reject(error);
        }

        // Retry logic for 5xx errors or network timeouts
        if (!config || !config.retry) {
            config.retry = 0;
        }

        if (config.retry < 3 && (error.code === 'ECONNABORTED' || response?.status >= 500)) {
            config.retry += 1;
            const backoff = config.retry * 1000;
            console.log(`🔄 Retrying request (Attempt ${config.retry}) in ${backoff}ms...`);
            await new Promise(resolve => setTimeout(resolve, backoff));
            return api(config);
        }

        return Promise.reject(error);
    }
);

export default api;
