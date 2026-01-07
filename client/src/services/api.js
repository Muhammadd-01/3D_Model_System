/**
 * API Service
 * Handles all HTTP requests to the backend
 */

import axios from 'axios';

const API_BASE = '/api';

// Create axios instance
const api = axios.create({
    baseURL: API_BASE,
    timeout: 30000,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Response interceptor for error handling
api.interceptors.response.use(
    (response) => response.data,
    (error) => {
        const message = error.response?.data?.error?.message || error.message;
        console.error('API Error:', message);
        throw new Error(message);
    }
);

// Texture API
export const texturesAPI = {
    /**
     * Upload a texture file
     * @param {File} file - Image file
     * @param {string} type - Garment type (kameez, trouser, dupatta)
     * @param {string} name - Optional display name
     * @returns {Promise<Object>} Created texture
     */
    upload: async (file, type, name = '') => {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('type', type);
        if (name) formData.append('name', name);

        return api.post('/textures', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });
    },

    /**
     * List textures with filtering
     * @param {Object} params - Query parameters
     * @returns {Promise<Object>} Paginated textures
     */
    list: (params = {}) => api.get('/textures', { params }),

    /**
     * Get texture by ID
     * @param {string} id - Texture ID
     * @returns {Promise<Object>} Texture data
     */
    get: (id) => api.get(`/textures/${id}`),

    /**
     * Delete a texture
     * @param {string} id - Texture ID
     * @returns {Promise<Object>} Success response
     */
    delete: (id) => api.delete(`/textures/${id}`),
};

// Preset API
export const presetsAPI = {
    /**
     * Get all pose presets
     * @returns {Promise<Object>} Pose presets
     */
    getPoses: () => api.get('/presets/poses'),

    /**
     * Get all drape presets
     * @returns {Promise<Object>} Drape presets
     */
    getDrapes: () => api.get('/presets/drapes'),

    /**
     * Get all presets
     * @param {string} type - Optional type filter
     * @returns {Promise<Object>} Presets
     */
    getAll: (type) => api.get('/presets', { params: { type } }),
};

// Render API
export const rendersAPI = {
    /**
     * Create a new render job
     * @param {Object} config - Render configuration
     * @returns {Promise<Object>} Created job
     */
    create: (config) => api.post('/renders', config),

    /**
     * Get render job status
     * @param {string} id - Job ID
     * @returns {Promise<Object>} Job status
     */
    get: (id) => api.get(`/renders/${id}`),

    /**
     * List render jobs
     * @param {Object} params - Query parameters
     * @returns {Promise<Object>} Paginated jobs
     */
    list: (params = {}) => api.get('/renders', { params }),

    /**
     * Cancel a queued job
     * @param {string} id - Job ID
     * @returns {Promise<Object>} Success response
     */
    cancel: (id) => api.delete(`/renders/${id}`),

    /**
     * Get queue statistics
     * @returns {Promise<Object>} Queue stats
     */
    getQueueStats: () => api.get('/renders/stats/queue'),
};

// WebSocket connection for real-time updates
export class RenderWebSocket {
    constructor(onMessage, onError) {
        this.ws = null;
        this.onMessage = onMessage;
        this.onError = onError;
        this.reconnectAttempts = 0;
        this.maxReconnects = 5;
    }

    connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws`;

        this.ws = new WebSocket(wsUrl);

        this.ws.onopen = () => {
            console.log('WebSocket connected');
            this.reconnectAttempts = 0;
        };

        this.ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                this.onMessage(data);
            } catch (error) {
                console.error('WebSocket message parse error:', error);
            }
        };

        this.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            if (this.onError) this.onError(error);
        };

        this.ws.onclose = () => {
            console.log('WebSocket disconnected');
            this.attemptReconnect();
        };
    }

    attemptReconnect() {
        if (this.reconnectAttempts < this.maxReconnects) {
            this.reconnectAttempts++;
            console.log(`Reconnecting... (${this.reconnectAttempts}/${this.maxReconnects})`);
            setTimeout(() => this.connect(), 2000 * this.reconnectAttempts);
        }
    }

    subscribe(jobId) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({ event: 'subscribe', jobId }));
        }
    }

    disconnect() {
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
    }
}

// Health check
export const healthCheck = () =>
    axios.get('/health').then(res => res.data);

export default api;
