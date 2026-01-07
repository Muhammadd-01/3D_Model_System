/**
 * Texture Model
 * Schema for storing texture metadata in MongoDB
 */

const mongoose = require('mongoose');

const textureSchema = new mongoose.Schema({
    // Display name for the texture
    name: {
        type: String,
        required: [true, 'Texture name is required'],
        trim: true,
        maxlength: [100, 'Name cannot exceed 100 characters']
    },

    // Type of garment this texture is for
    type: {
        type: String,
        required: [true, 'Texture type is required'],
        enum: {
            values: ['kameez', 'trouser', 'dupatta'],
            message: '{VALUE} is not a valid texture type'
        }
    },

    // Original filename
    originalName: {
        type: String,
        required: true
    },

    // Stored filename (UUID-based)
    filename: {
        type: String,
        required: true,
        unique: true
    },

    // Relative path to the texture file
    path: {
        type: String,
        required: true
    },

    // File size in bytes
    size: {
        type: Number,
        required: true
    },

    // MIME type
    mimeType: {
        type: String,
        required: true,
        enum: ['image/png', 'image/jpeg', 'image/jpg', 'image/webp']
    },

    // Image dimensions
    dimensions: {
        width: { type: Number },
        height: { type: Number }
    },

    // Optional thumbnail path
    thumbnail: {
        type: String
    },

    // Tags for organization
    tags: [{
        type: String,
        trim: true
    }],

    // Whether this is a default/system texture
    isDefault: {
        type: Boolean,
        default: false
    },

    // Usage count (for analytics)
    usageCount: {
        type: Number,
        default: 0
    }
}, {
    timestamps: true, // Adds createdAt and updatedAt
    toJSON: { virtuals: true },
    toObject: { virtuals: true }
});

// Indexes for common queries
textureSchema.index({ type: 1, createdAt: -1 });
textureSchema.index({ name: 'text', tags: 'text' });

// Virtual for full URL (when serving)
textureSchema.virtual('url').get(function () {
    return `/assets/textures/uploaded/${this.filename}`;
});

// Pre-save hook to ensure filename is unique
textureSchema.pre('save', async function (next) {
    if (this.isNew && !this.filename) {
        const { v4: uuidv4 } = require('uuid');
        const ext = this.originalName.split('.').pop();
        this.filename = `${uuidv4()}.${ext}`;
    }
    next();
});

// Static method to find by type
textureSchema.statics.findByType = function (type, options = {}) {
    const { page = 1, limit = 20 } = options;
    return this.find({ type })
        .sort({ createdAt: -1 })
        .skip((page - 1) * limit)
        .limit(limit);
};

// Instance method to increment usage
textureSchema.methods.incrementUsage = function () {
    this.usageCount += 1;
    return this.save();
};

const Texture = mongoose.model('Texture', textureSchema);

module.exports = Texture;
