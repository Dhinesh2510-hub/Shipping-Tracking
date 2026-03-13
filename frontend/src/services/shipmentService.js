import api from './api';

const shipmentService = {
    getShipments: async (q = '', skip = 0, limit = 10) => {
        try {
            const response = await api.get(`/shipments/?q=${q}&skip=${skip}&limit=${limit}`);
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

    getDeliverySuccessRate: async () => {
        const response = await api.get('/analytics/success-rate');
        return response.data;
    },

    getAverageDeliveryTime: async () => {
        const response = await api.get('/analytics/average-delivery-time');
        return response.data;
    },

    getDelayAnalysis: async () => {
        const response = await api.get('/analytics/delay-analysis');
        return response.data;
    },

    getShipmentVolumeTrends: async (days = 30) => {
        const response = await api.get(`/analytics/volume-trends?days=${days}`);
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

    getShipmentTelemetry: async (shipmentId) => {
        const response = await api.get(`/shipments/${shipmentId}/telemetry`);
        return response.data;
    },

    getShipmentBlockchainProof: async (shipmentId) => {
        const response = await api.get(`/shipments/${shipmentId}/blockchain`);
        return response.data;
    },

    clearAllNotifications: async () => {
        const response = await api.delete('/notifications/clear-all');
        return response.data;
    },
    
    getVaultFiles: async () => {
        const response = await api.get('/shipments/vault/files');
        return response.data;
    }
};

export default shipmentService;
