/**
 * Preset Routes
 * API endpoints for pose and drape preset management
 */

const express = require('express');
const { param, query, validationResult } = require('express-validator');
const Preset = require('../models/Preset');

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
 * @route   GET /api/presets/poses
 * @desc    Get all pose presets
 * @access  Public
 */
router.get('/poses', async (req, res) => {
    try {
        const poses = await Preset.findByType('pose');

        res.json({
            success: true,
            data: poses
        });

    } catch (error) {
        console.error('List poses error:', error);
        res.status(500).json({
            success: false,
            error: {
                code: 'LIST_ERROR',
                message: error.message
            }
        });
    }
});

/**
 * @route   GET /api/presets/drapes
 * @desc    Get all drape presets
 * @access  Public
 */
router.get('/drapes', async (req, res) => {
    try {
        const drapes = await Preset.findByType('drape');

        res.json({
            success: true,
            data: drapes
        });

    } catch (error) {
        console.error('List drapes error:', error);
        res.status(500).json({
            success: false,
            error: {
                code: 'LIST_ERROR',
                message: error.message
            }
        });
    }
});

/**
 * @route   GET /api/presets
 * @desc    Get all presets
 * @access  Public
 */
router.get('/',
    [
        query('type')
            .optional()
            .isIn(['pose', 'drape'])
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            const { type } = req.query;

            let presets;
            if (type) {
                presets = await Preset.findByType(type);
            } else {
                presets = await Preset.find({ isActive: true }).sort({ type: 1, order: 1 });
            }

            res.json({
                success: true,
                data: presets
            });

        } catch (error) {
            console.error('List presets error:', error);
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
 * @route   GET /api/presets/:identifier
 * @desc    Get a preset by identifier
 * @access  Public
 */
router.get('/:identifier',
    [
        param('identifier')
            .trim()
            .notEmpty()
            .withMessage('Identifier is required')
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            const preset = await Preset.findByIdentifier(req.params.identifier);

            if (!preset) {
                return res.status(404).json({
                    success: false,
                    error: {
                        code: 'NOT_FOUND',
                        message: 'Preset not found'
                    }
                });
            }

            res.json({
                success: true,
                data: preset
            });

        } catch (error) {
            console.error('Get preset error:', error);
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
 * @route   POST /api/presets/seed
 * @desc    Seed default presets (admin only)
 * @access  Public (should be protected in production)
 */
router.post('/seed', async (req, res) => {
    try {
        await Preset.seedDefaults();

        res.json({
            success: true,
            message: 'Default presets seeded successfully'
        });

    } catch (error) {
        console.error('Seed presets error:', error);
        res.status(500).json({
            success: false,
            error: {
                code: 'SEED_ERROR',
                message: error.message
            }
        });
    }
});

module.exports = router;
