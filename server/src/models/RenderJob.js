/**
 * RenderJob Model
 * Schema for tracking render job status and metadata
 */

const mongoose = require('mongoose');
const { v4: uuidv4 } = require('uuid');

const renderJobSchema = new mongoose.Schema({
    // Unique job ID
    jobId: {
        type: String,
        required: true,
        unique: true,
        default: () => `job_${uuidv4().slice(0, 8)}`
    },

    // Job status
    status: {
        type: String,
        required: true,
        enum: ['queued', 'processing', 'complete', 'failed', 'cancelled'],
        default: 'queued'
    },

    // Render type
    type: {
        type: String,
        required: true,
        enum: ['image', 'video'],
        default: 'image'
    },

    // Render configuration
    config: {
        // Texture references
        textures: {
            kameez: { type: mongoose.Schema.Types.ObjectId, ref: 'Texture' },
            trouser: { type: mongoose.Schema.Types.ObjectId, ref: 'Texture' },
            dupatta: { type: mongoose.Schema.Types.ObjectId, ref: 'Texture' }
        },

        // Color overlays (hex strings)
        colors: {
            kameez: { type: String, default: '#FFFFFF' },
            trouser: { type: String, default: '#FFFFFF' },
            dupatta: { type: String, default: '#FFFFFF' }
        },

        // Pose preset identifier
        pose: { type: String, required: true },

        // Drape preset identifier
        drape: { type: String, required: true },

        // Quality setting
        quality: {
            type: String,
            enum: ['preview', 'medium', 'high', 'production'],
            default: 'medium'
        },

        // Video duration (for video type)
        videoDuration: {
            type: Number,
            default: 5,
            min: 3,
            max: 15
        }
    },

    // Progress tracking
    progress: {
        type: Number,
        default: 0,
        min: 0,
        max: 100
    },

    // Current progress message
    progressMessage: {
        type: String
    },

    // Queue position (when queued)
    queuePosition: {
        type: Number
    },

    // Estimated time to complete (seconds)
    estimatedTime: {
        type: Number
    },

    // Output information
    output: {
        // Output file path
        path: { type: String },

        // Public URL
        url: { type: String },

        // File size in bytes
        size: { type: Number },

        // Image dimensions
        dimensions: {
            width: { type: Number },
            height: { type: Number }
        }
    },

    // Render time in seconds
    renderTime: {
        type: Number
    },

    // Error information (if failed)
    error: {
        message: { type: String },
        code: { type: String },
        stack: { type: String }
    },

    // Bull queue job ID
    bullJobId: {
        type: String
    },

    // Timestamps for tracking
    queuedAt: {
        type: Date,
        default: Date.now
    },

    startedAt: {
        type: Date
    },

    completedAt: {
        type: Date
    },

    failedAt: {
        type: Date
    }
}, {
    timestamps: true
});

// Indexes
renderJobSchema.index({ status: 1, createdAt: -1 });
renderJobSchema.index({ jobId: 1 }, { unique: true });
renderJobSchema.index({ bullJobId: 1 });

// Virtual for duration
renderJobSchema.virtual('duration').get(function () {
    if (this.completedAt && this.startedAt) {
        return (this.completedAt - this.startedAt) / 1000;
    }
    return null;
});

// Update status to processing
renderJobSchema.methods.markProcessing = function () {
    this.status = 'processing';
    this.startedAt = new Date();
    return this.save();
};

// Update progress
renderJobSchema.methods.updateProgress = function (progress, message) {
    this.progress = progress;
    if (message) {
        this.progressMessage = message;
    }
    return this.save();
};

// Mark as complete
renderJobSchema.methods.markComplete = function (outputData) {
    this.status = 'complete';
    this.completedAt = new Date();
    this.progress = 100;
    this.progressMessage = 'Render complete';

    if (outputData) {
        this.output = outputData;
        if (this.startedAt) {
            this.renderTime = (this.completedAt - this.startedAt) / 1000;
        }
    }

    return this.save();
};

// Mark as failed
renderJobSchema.methods.markFailed = function (error) {
    this.status = 'failed';
    this.failedAt = new Date();
    this.error = {
        message: error.message || String(error),
        code: error.code,
        stack: error.stack
    };

    return this.save();
};

// Cancel job
renderJobSchema.methods.cancel = function () {
    if (this.status !== 'queued') {
        throw new Error('Cannot cancel job that is not queued');
    }
    this.status = 'cancelled';
    return this.save();
};

// Static: Get queue position for a job
renderJobSchema.statics.getQueuePosition = async function (jobId) {
    const queuedJobs = await this.find({ status: 'queued' })
        .sort({ createdAt: 1 })
        .select('jobId');

    const index = queuedJobs.findIndex(j => j.jobId === jobId);
    return index === -1 ? null : index + 1;
};

// Static: Get active job count
renderJobSchema.statics.getActiveCount = function () {
    return this.countDocuments({ status: { $in: ['queued', 'processing'] } });
};

// Static: Get recent jobs
renderJobSchema.statics.getRecent = function (options = {}) {
    const { status, limit = 20, page = 1 } = options;

    const query = status ? { status } : {};

    return this.find(query)
        .sort({ createdAt: -1 })
        .skip((page - 1) * limit)
        .limit(limit)
        .populate('config.textures.kameez config.textures.trouser config.textures.dupatta');
};

const RenderJob = mongoose.model('RenderJob', renderJobSchema);

module.exports = RenderJob;
