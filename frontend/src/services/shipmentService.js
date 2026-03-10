import api from './api';

const shipmentService = {
    getShipments: async (q = '') => {
        try {
            const response = await api.get(`/shipments/?q=${q}`);
            console.log('📦 Shipment data received:', response.data);
            return response.data;
        } catch (err) {
            console.error('❌ Error in getShipments:', err);
            throw err;
        }
    },

    createShipment: async (data) => {
        const response = await api.post('/shipments/', data);
        return response.data;
    },

    getAnalytics: async () => {
        const response = await api.get('/analytics/shipment-trends');
        return response.data;
    },

    getCourierPerformance: async () => {
        const response = await api.get('/analytics/courier-performance');
        return response.data;
    },

    getProviders: async () => {
        const response = await api.get('/shipments/providers');
        return response.data;
    },

    getOverviewStats: async () => {
        const response = await api.get('/analytics/overview-stats');
        return response.data;
    },

    getShipmentTrends: async () => {
        const response = await api.get('/analytics/shipment-trends');
        return response.data;
    },

    getNotifications: async () => {
        const response = await api.get('/notifications/');
        return response.data;
    },

    markNotificationAsRead: async (id) => {
        const response = await api.put(`/notifications/${id}/read`, {});
        return response.data;
    },

    trackByNumber: async (trackingNumber) => {
        const response = await api.get(`/shipments/track/${trackingNumber}`);
        return response.data;
    },

    clearAllNotifications: async () => {
        const response = await api.delete('/notifications/clear-all');
        return response.data;
    }
};

export default shipmentService;
