/**
 * Texture Routes
 * API endpoints for texture upload and management
 */

const express = require('express');
const multer = require('multer');
const path = require('path');
const fs = require('fs').promises;
const { v4: uuidv4 } = require('uuid');
const { body, param, query, validationResult } = require('express-validator');
const Texture = require('../models/Texture');

const router = express.Router();

// Configure multer storage
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        const uploadPath = path.resolve(process.env.UPLOAD_PATH || '../blender/assets/textures/uploaded');
        cb(null, uploadPath);
    },
    filename: (req, file, cb) => {
        const ext = path.extname(file.originalname);
        const filename = `${uuidv4()}${ext}`;
        cb(null, filename);
    }
});

// File filter
const fileFilter = (req, file, cb) => {
    const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/webp'];
    if (allowedTypes.includes(file.mimetype)) {
        cb(null, true);
    } else {
        cb(new Error('Invalid file type. Only PNG, JPEG, and WebP are allowed.'), false);
    }
};

const upload = multer({
    storage,
    fileFilter,
    limits: {
        fileSize: parseInt(process.env.MAX_FILE_SIZE) || 52428800 // 50MB default
    }
});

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
 * @route   POST /api/textures
 * @desc    Upload a new texture
 * @access  Public
 */
router.post('/',
    upload.single('file'),
    [
        body('type')
            .isIn(['kameez', 'trouser', 'dupatta'])
            .withMessage('Type must be kameez, trouser, or dupatta'),
        body('name')
            .optional()
            .trim()
            .isLength({ max: 100 })
            .withMessage('Name cannot exceed 100 characters')
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            if (!req.file) {
                return res.status(400).json({
                    success: false,
                    error: {
                        code: 'NO_FILE',
                        message: 'No file uploaded'
                    }
                });
            }

            const { type, name, tags } = req.body;

            const texture = new Texture({
                name: name || req.file.originalname.replace(/\.[^/.]+$/, ''),
                type,
                originalName: req.file.originalname,
                filename: req.file.filename,
                path: req.file.path,
                size: req.file.size,
                mimeType: req.file.mimetype,
                tags: tags ? tags.split(',').map(t => t.trim()) : []
            });

            await texture.save();

            res.status(201).json({
                success: true,
                data: texture
            });

        } catch (error) {
            // Clean up uploaded file on error
            if (req.file) {
                await fs.unlink(req.file.path).catch(() => { });
            }

            console.error('Texture upload error:', error);
            res.status(500).json({
                success: false,
                error: {
                    code: 'UPLOAD_ERROR',
                    message: error.message
                }
            });
        }
    }
);

/**
 * @route   GET /api/textures
 * @desc    List all textures with pagination and filtering
 * @access  Public
 */
router.get('/',
    [
        query('type')
            .optional()
            .isIn(['kameez', 'trouser', 'dupatta', 'all']),
        query('page')
            .optional()
            .isInt({ min: 1 })
            .toInt(),
        query('limit')
            .optional()
            .isInt({ min: 1, max: 100 })
            .toInt()
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            const { type, page = 1, limit = 20, search } = req.query;

            const query = {};

            if (type && type !== 'all') {
                query.type = type;
            }

            if (search) {
                query.$text = { $search: search };
            }

            const [textures, total] = await Promise.all([
                Texture.find(query)
                    .sort({ createdAt: -1 })
                    .skip((page - 1) * limit)
                    .limit(limit),
                Texture.countDocuments(query)
            ]);

            res.json({
                success: true,
                data: textures,
                pagination: {
                    page,
                    limit,
                    total,
                    pages: Math.ceil(total / limit)
                }
            });

        } catch (error) {
            console.error('List textures error:', error);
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
 * @route   GET /api/textures/:id
 * @desc    Get a single texture by ID
 * @access  Public
 */
router.get('/:id',
    [
        param('id').isMongoId().withMessage('Invalid texture ID')
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            const texture = await Texture.findById(req.params.id);

            if (!texture) {
                return res.status(404).json({
                    success: false,
                    error: {
                        code: 'NOT_FOUND',
                        message: 'Texture not found'
                    }
                });
            }

            res.json({
                success: true,
                data: texture
            });

        } catch (error) {
            console.error('Get texture error:', error);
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
 * @route   DELETE /api/textures/:id
 * @desc    Delete a texture
 * @access  Public
 */
router.delete('/:id',
    [
        param('id').isMongoId().withMessage('Invalid texture ID')
    ],
    handleValidationErrors,
    async (req, res) => {
        try {
            const texture = await Texture.findById(req.params.id);

            if (!texture) {
                return res.status(404).json({
                    success: false,
                    error: {
                        code: 'NOT_FOUND',
                        message: 'Texture not found'
                    }
                });
            }

            // Delete the file
            const filePath = path.resolve(process.env.UPLOAD_PATH || '../blender/assets/textures/uploaded', texture.filename);
            await fs.unlink(filePath).catch(() => { });

            // Delete from database
            await texture.deleteOne();

            res.json({
                success: true,
                message: 'Texture deleted successfully'
            });

        } catch (error) {
            console.error('Delete texture error:', error);
            res.status(500).json({
                success: false,
                error: {
                    code: 'DELETE_ERROR',
                    message: error.message
                }
            });
        }
    }
);

module.exports = router;
