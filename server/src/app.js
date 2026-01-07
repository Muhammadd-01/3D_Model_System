/**
 * Express Application Entry Point
 * Main server configuration and startup
 */

require('dotenv').config();

const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const rateLimit = require('express-rate-limit');
const path = require('path');
const http = require('http');
const WebSocket = require('ws');

const { connectDB } = require('./config/db');
const { registerWSClient, unregisterWSClient } = require('./workers/renderWorker');
const blenderService = require('./services/blenderService');
const Preset = require('./models/Preset');

// Import routes
const textureRoutes = require('./routes/textures');
const presetRoutes = require('./routes/presets');
const renderRoutes = require('./routes/renders');

// Initialize Express
const app = express();
const server = http.createServer(app);

// WebSocket server
const wss = new WebSocket.Server({ server, path: '/ws' });

// WebSocket connection handler
wss.on('connection', (ws) => {
    console.log('[WebSocket] Client connected');

    ws.on('message', (message) => {
        try {
            const data = JSON.parse(message);

            if (data.event === 'subscribe' && data.jobId) {
                registerWSClient(data.jobId, ws);
                ws.jobId = data.jobId;
                console.log(`[WebSocket] Client subscribed to job: ${data.jobId}`);
            }
        } catch (error) {
            console.error('[WebSocket] Invalid message:', error);
        }
    });

    ws.on('close', () => {
        if (ws.jobId) {
            unregisterWSClient(ws.jobId);
        }
        console.log('[WebSocket] Client disconnected');
    });

    ws.on('error', (error) => {
        console.error('[WebSocket] Error:', error);
    });
});

// Security middleware
app.use(helmet({
    crossOriginResourcePolicy: { policy: 'cross-origin' }
}));

// CORS configuration
app.use(cors({
    origin: process.env.CORS_ORIGIN || 'http://localhost:5173',
    credentials: true
}));

// Body parsing
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Logging
if (process.env.NODE_ENV !== 'test') {
    app.use(morgan('dev'));
}

// Rate limiting
const limiter = rateLimit({
    windowMs: 60 * 1000, // 1 minute
    max: 100,
    message: {
        success: false,
        error: {
            code: 'RATE_LIMITED',
            message: 'Too many requests, please try again later'
        }
    }
});
app.use('/api', limiter);

// Static files for renders
app.use('/renders', express.static(path.resolve(process.env.RENDER_OUTPUT_PATH || '../blender/output')));
app.use('/assets', express.static(path.resolve('../blender/assets')));

// API Routes
app.use('/api/textures', textureRoutes);
app.use('/api/presets', presetRoutes);
app.use('/api/renders', renderRoutes);

// Health check
app.get('/health', async (req, res) => {
    let blenderAvailable = false;
    let blenderVersion = null;

    try {
        blenderAvailable = await blenderService.validateBlender();
        if (blenderAvailable) {
            blenderVersion = await blenderService.getVersion();
        }
    } catch (error) {
        console.warn('Blender health check failed:', error.message);
    }

    res.json({
        status: 'ok',
        timestamp: new Date().toISOString(),
        blender: blenderAvailable ? 'available' : 'unavailable',
        blenderVersion,
        environment: process.env.NODE_ENV
    });
});

// API docs route
app.get('/api', (req, res) => {
    res.json({
        message: '3D Fashion Model API',
        version: '1.0.0',
        endpoints: {
            textures: '/api/textures',
            presets: '/api/presets',
            renders: '/api/renders',
            health: '/health',
            websocket: '/ws'
        }
    });
});

// 404 handler
app.use((req, res) => {
    res.status(404).json({
        success: false,
        error: {
            code: 'NOT_FOUND',
            message: `Route not found: ${req.method} ${req.path}`
        }
    });
});

// Error handler
app.use((err, req, res, next) => {
    console.error('Server error:', err);

    // Handle multer errors
    if (err.code === 'LIMIT_FILE_SIZE') {
        return res.status(413).json({
            success: false,
            error: {
                code: 'FILE_TOO_LARGE',
                message: 'File size exceeds the limit'
            }
        });
    }

    res.status(err.status || 500).json({
        success: false,
        error: {
            code: err.code || 'INTERNAL_ERROR',
            message: process.env.NODE_ENV === 'production'
                ? 'An unexpected error occurred'
                : err.message
        }
    });
});

// Start server
const PORT = process.env.PORT || 5000;

const startServer = async () => {
    try {
        // Connect to MongoDB
        await connectDB();

        // Seed default presets
        await Preset.seedDefaults();

        // Create required directories
        const fs = require('fs').promises;
        const dirs = [
            path.resolve(process.env.UPLOAD_PATH || '../blender/assets/textures/uploaded'),
            path.resolve(process.env.RENDER_OUTPUT_PATH || '../blender/output'),
            path.resolve('../blender/output/images'),
            path.resolve('../blender/output/videos')
        ];

        for (const dir of dirs) {
            await fs.mkdir(dir, { recursive: true });
        }

        // Start listening
        server.listen(PORT, () => {
            console.log('\n' + '='.repeat(50));
            console.log('🚀 3D Fashion Model API Server');
            console.log('='.repeat(50));
            console.log(`📡 HTTP Server: http://localhost:${PORT}`);
            console.log(`🔌 WebSocket:   ws://localhost:${PORT}/ws`);
            console.log(`📁 Environment: ${process.env.NODE_ENV || 'development'}`);
            console.log('='.repeat(50) + '\n');
        });

    } catch (error) {
        console.error('Failed to start server:', error);
        process.exit(1);
    }
};

// Graceful shutdown
process.on('SIGINT', async () => {
    console.log('\n Shutting down gracefully...');

    server.close(() => {
        console.log('HTTP server closed');
    });

    wss.close(() => {
        console.log('WebSocket server closed');
    });

    const { closeDB } = require('./config/db');
    await closeDB();

    process.exit(0);
});

startServer();

module.exports = { app, server };
