/**
 * Render Worker
 * Bull queue worker that processes render jobs asynchronously
 */

const Queue = require('bull');
const path = require('path');
const RenderJob = require('../models/RenderJob');
const Texture = require('../models/Texture');
const blenderService = require('../services/blenderService');
const { redisConfig } = require('../config/redis');

// Create the render queue
const renderQueue = new Queue('render-jobs', {
    redis: redisConfig,
    defaultJobOptions: {
        attempts: 2,
        backoff: {
            type: 'exponential',
            delay: 5000
        },
        removeOnComplete: 100, // Keep last 100 completed jobs
        removeOnFail: 50
    }
});

// WebSocket clients for progress updates
let wsClients = new Map();

/**
 * Register a WebSocket client for job updates
 * @param {string} jobId - Job ID to subscribe to
 * @param {WebSocket} ws - WebSocket connection
 */
function registerWSClient(jobId, ws) {
    wsClients.set(jobId, ws);
}

/**
 * Unregister a WebSocket client
 * @param {string} jobId - Job ID to unsubscribe from
 */
function unregisterWSClient(jobId) {
    wsClients.delete(jobId);
}

/**
 * Send update to subscribed WebSocket client
 * @param {string} jobId - Job ID
 * @param {Object} data - Data to send
 */
function notifyClient(jobId, data) {
    const ws = wsClients.get(jobId);
    if (ws && ws.readyState === 1) { // WebSocket.OPEN
        ws.send(JSON.stringify(data));
    }
}

/**
 * Resolve texture paths from database IDs
 * @param {Object} textureIds - Object with texture IDs
 * @returns {Promise<Object>} Resolved texture paths
 */
async function resolveTexturePaths(textureIds) {
    const paths = {};
    const uploadPath = path.resolve(process.env.UPLOAD_PATH || '../blender/assets/textures/uploaded');

    for (const [garment, textureId] of Object.entries(textureIds || {})) {
        if (textureId) {
            const texture = await Texture.findById(textureId);
            if (texture) {
                paths[garment] = path.join(uploadPath, texture.filename);
                await texture.incrementUsage();
            }
        }
    }

    return paths;
}

// Process jobs
renderQueue.process(process.env.MAX_CONCURRENT_RENDERS || 2, async (bullJob) => {
    const { jobId } = bullJob.data;

    console.log(`[RenderWorker] Processing job: ${jobId}`);

    // Find the job in database
    const job = await RenderJob.findOne({ jobId });

    if (!job) {
        throw new Error(`Job not found: ${jobId}`);
    }

    // Update job status to processing
    await job.markProcessing();
    notifyClient(jobId, { event: 'processing', jobId });

    try {
        // Resolve texture paths
        const texturePaths = await resolveTexturePaths(job.config.textures);

        // Progress callback
        const onProgress = async (progress, message) => {
            await job.updateProgress(progress, message);
            notifyClient(jobId, {
                event: 'progress',
                jobId,
                progress,
                message
            });

            // Also update Bull job progress
            bullJob.progress(progress);
        };

        // Execute render
        const result = await blenderService.render(job, texturePaths, onProgress);

        // Mark as complete
        await job.markComplete(result.output);

        notifyClient(jobId, {
            event: 'complete',
            jobId,
            output: result.output
        });

        console.log(`[RenderWorker] Job ${jobId} completed successfully`);

        return result;

    } catch (error) {
        console.error(`[RenderWorker] Job ${jobId} failed:`, error.message);

        await job.markFailed(error);

        notifyClient(jobId, {
            event: 'failed',
            jobId,
            error: error.message
        });

        throw error;
    }
});

// Queue event handlers
renderQueue.on('completed', (job, result) => {
    console.log(`[RenderQueue] Job ${job.data.jobId} completed`);
});

renderQueue.on('failed', (job, error) => {
    console.error(`[RenderQueue] Job ${job.data.jobId} failed:`, error.message);
});

renderQueue.on('stalled', (job) => {
    console.warn(`[RenderQueue] Job ${job.data.jobId} stalled`);
});

renderQueue.on('error', (error) => {
    console.error('[RenderQueue] Queue error:', error);
});

/**
 * Add a job to the render queue
 * @param {string} jobId - Job ID from database
 * @returns {Promise<Object>} Bull job
 */
async function addToQueue(jobId) {
    const bullJob = await renderQueue.add(
        { jobId },
        {
            jobId: jobId, // Use our job ID as Bull's job ID
            priority: 0
        }
    );

    // Update the database job with Bull job ID
    await RenderJob.findOneAndUpdate(
        { jobId },
        { bullJobId: bullJob.id }
    );

    return bullJob;
}

/**
 * Get queue statistics
 * @returns {Promise<Object>} Queue stats
 */
async function getQueueStats() {
    const [waiting, active, completed, failed] = await Promise.all([
        renderQueue.getWaitingCount(),
        renderQueue.getActiveCount(),
        renderQueue.getCompletedCount(),
        renderQueue.getFailedCount()
    ]);

    return { waiting, active, completed, failed };
}

/**
 * Cancel a job in the queue
 * @param {string} jobId - Job ID
 * @returns {Promise<boolean>} Whether job was cancelled
 */
async function cancelJob(jobId) {
    const job = await renderQueue.getJob(jobId);

    if (job) {
        const state = await job.getState();

        if (state === 'waiting' || state === 'delayed') {
            await job.remove();
            return true;
        }
    }

    return false;
}

module.exports = {
    renderQueue,
    addToQueue,
    getQueueStats,
    cancelJob,
    registerWSClient,
    unregisterWSClient
};
