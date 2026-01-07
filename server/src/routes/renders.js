/**
 * Render Routes
 * API endpoints for render job management
 */

const express = require('express');
const { body, param, query, validationResult } = require('express-validator');
const RenderJob = require('../models/RenderJob');
const Texture = require('../models/Texture');
const Preset = require('../models/Preset');
const { addToQueue, getQueueStats, cancelJob } = require('../workers/renderWorker');

const router = express.Router();

// Validation middleware
const handleValidationErrors = (req, res, next) => {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
        return res.status(400).json({
            success: false,
            error: {
                code: 'VALIDATION_ERROR',
                message: 'Invalid request data',
                details: errors.array()
            }
        });
    }
    next();
};

/**
 * Validate hex color
 */
const isHexColor = (value) => {
    if (!value) return true; // Optional
    return /^#[0-9A-Fa-f]{6}$/.test(value);
};

/**
 * @route   POST /api/renders
 * @desc    Create a new render job
 * @access  Public
 */
router.post('/',
    [
        body('type')
            .isIn(['image', 'video'])
            .withMessage('Type must be image or video'),
        body('config.textures.kameez')
            .isMongoId()
            .withMessage('Invalid kameez texture ID'),
        body('config.textures.trouser')
            .isMongoId()
            .withMessage('Invalid trouser texture ID'),
        body('config.textures.dupatta')
            .isMongoId()
            .withMessage('Invalid dupatta texture ID'),
        body('config.colors.kameez')
            .optional()
            .custom(isHexColor)
            .withMessage('Invalid kameez color (use hex format #RRGGBB)'),
        body('config.colors.trouser')
            .optional()
            .custom(isHexColor)
            .withMessage('Invalid trouser color'),
        body('config.colors.dupatta')
            .optional()
            .custom(isHexColor)
            .withMessage('Invalid dupatta color'),
        body('config.pose')
            .notEmpty()
            .withMessage('Pose is required'),
        body('config.drape')
            .notEmpty()
            .withMessage('Drape is required'),
        body('config.quality')
            .optional()
            .isIn(['preview', 'medium', 'high', 'production']),
        body('config.videoDuration')
            .optional()
            .isInt({ min: 3, max: 15 })
            .withMessage('Video duration must be between 3 and 15 seconds')
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            const { type, config } = req.body;

            // Validate textures exist
            const textureIds = [
                config.textures.kameez,
                config.textures.trouser,
                config.textures.dupatta
            ];

            const textures = await Texture.find({ _id: { $in: textureIds } });

            if (textures.length !== 3) {
                return res.status(400).json({
                    success: false,
                    error: {
                        code: 'INVALID_TEXTURES',
                        message: 'One or more texture IDs are invalid'
                    }
                });
            }

            // Validate presets exist
            const pose = await Preset.findByIdentifier(config.pose);
            const drape = await Preset.findByIdentifier(config.drape);

            if (!pose) {
                return res.status(400).json({
                    success: false,
                    error: {
                        code: 'INVALID_POSE',
                        message: `Pose preset not found: ${config.pose}`
                    }
                });
            }

            if (!drape) {
                return res.status(400).json({
                    success: false,
                    error: {
                        code: 'INVALID_DRAPE',
                        message: `Drape preset not found: ${config.drape}`
                    }
                });
            }

            // Check queue capacity
            const stats = await getQueueStats();
            const maxQueue = 50;

            if (stats.waiting >= maxQueue) {
                return res.status(429).json({
                    success: false,
                    error: {
                        code: 'QUEUE_FULL',
                        message: 'Render queue is full. Please try again later.'
                    }
                });
            }

            // Create render job
            const job = new RenderJob({
                type,
                config: {
                    textures: config.textures,
                    colors: config.colors || {},
                    pose: config.pose,
                    drape: config.drape,
                    quality: config.quality || 'medium',
                    videoDuration: config.videoDuration || 5
                },
                queuePosition: stats.waiting + 1,
                estimatedTime: type === 'video' ? 300 : 60 // Rough estimates in seconds
            });

            await job.save();

            // Add to render queue
            await addToQueue(job.jobId);

            res.status(201).json({
                success: true,
                data: {
                    _id: job._id,
                    jobId: job.jobId,
                    status: job.status,
                    position: job.queuePosition,
                    estimatedTime: job.estimatedTime,
                    createdAt: job.createdAt
                }
            });

        } catch (error) {
            console.error('Create render job error:', error);
            res.status(500).json({
                success: false,
                error: {
                    code: 'CREATE_ERROR',
                    message: error.message
                }
            });
        }
    }
);

/**
 * @route   GET /api/renders/:id
 * @desc    Get render job status
 * @access  Public
 */
router.get('/:id',
    [
        param('id')
            .notEmpty()
            .withMessage('Job ID is required')
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            // Try to find by jobId first, then by MongoDB _id
            let job = await RenderJob.findOne({ jobId: req.params.id });

            if (!job) {
                job = await RenderJob.findById(req.params.id);
            }

            if (!job) {
                return res.status(404).json({
                    success: false,
                    error: {
                        code: 'NOT_FOUND',
                        message: 'Render job not found'
                    }
                });
            }

            // Update queue position if still queued
            if (job.status === 'queued') {
                job.queuePosition = await RenderJob.getQueuePosition(job.jobId);
            }

            res.json({
                success: true,
                data: job
            });

        } catch (error) {
            console.error('Get render job error:', error);
            res.status(500).json({
                success: false,
                error: {
                    code: 'GET_ERROR',
                    message: error.message
                }
            });
        }
    }
);

/**
 * @route   GET /api/renders
 * @desc    List render jobs
 * @access  Public
 */
router.get('/',
    [
        query('status')
            .optional()
            .isIn(['queued', 'processing', 'complete', 'failed', 'cancelled']),
        query('page')
            .optional()
            .isInt({ min: 1 })
            .toInt(),
        query('limit')
            .optional()
            .isInt({ min: 1, max: 50 })
            .toInt()
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            const { status, page = 1, limit = 10 } = req.query;

            const jobs = await RenderJob.getRecent({ status, page, limit });
            const total = await RenderJob.countDocuments(status ? { status } : {});

            res.json({
                success: true,
                data: jobs,
                pagination: {
                    page,
                    limit,
                    total,
                    pages: Math.ceil(total / limit)
                }
            });

        } catch (error) {
            console.error('List render jobs error:', error);
            res.status(500).json({
                success: false,
                error: {
                    code: 'LIST_ERROR',
                    message: error.message
                }
            });
        }
    }
);

/**
 * @route   DELETE /api/renders/:id
 * @desc    Cancel a queued render job
 * @access  Public
 */
router.delete('/:id',
    [
        param('id')
            .notEmpty()
            .withMessage('Job ID is required')
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            let job = await RenderJob.findOne({ jobId: req.params.id });

            if (!job) {
                job = await RenderJob.findById(req.params.id);
            }

            if (!job) {
                return res.status(404).json({
                    success: false,
                    error: {
                        code: 'NOT_FOUND',
                        message: 'Render job not found'
                    }
                });
            }

            if (job.status !== 'queued') {
                return res.status(400).json({
                    success: false,
                    error: {
                        code: 'CANNOT_CANCEL',
                        message: `Cannot cancel job with status: ${job.status}`
                    }
                });
            }

            // Cancel in Bull queue
            await cancelJob(job.jobId);

            // Update database
            await job.cancel();

            res.json({
                success: true,
                message: 'Render job cancelled'
            });

        } catch (error) {
            console.error('Cancel render job error:', error);
            res.status(500).json({
                success: false,
                error: {
                    code: 'CANCEL_ERROR',
                    message: error.message
                }
            });
        }
    }
);

/**
 * @route   GET /api/renders/stats/queue
 * @desc    Get queue statistics
 * @access  Public
 */
router.get('/stats/queue', async (req, res) => {
    try {
        const stats = await getQueueStats();

        res.json({
            success: true,
            data: stats
        });

    } catch (error) {
        console.error('Get queue stats error:', error);
        res.status(500).json({
            success: false,
            error: {
                code: 'STATS_ERROR',
                message: error.message
            }
        });
    }
});

module.exports = router;
