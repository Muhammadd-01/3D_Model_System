/**
 * Preset Model
 * Schema for storing pose and drape presets in MongoDB
 */

const mongoose = require('mongoose');

const presetSchema = new mongoose.Schema({
    // Preset name
    name: {
        type: String,
        required: [true, 'Preset name is required'],
        trim: true,
        maxlength: [50, 'Name cannot exceed 50 characters']
    },

    // Type of preset
    type: {
        type: String,
        required: [true, 'Preset type is required'],
        enum: {
            values: ['pose', 'drape'],
            message: '{VALUE} is not a valid preset type'
        }
    },

    // Unique identifier for internal use
    identifier: {
        type: String,
        required: true,
        unique: true,
        trim: true
    },

    // Human-readable description
    description: {
        type: String,
        maxlength: [200, 'Description cannot exceed 200 characters']
    },

    // Thumbnail image path
    thumbnail: {
        type: String
    },

    // Preset data (flexible structure)
    data: {
        type: mongoose.Schema.Types.Mixed,
        required: true
    },

    // For drape presets: shape key name in Blender
    shapeKeyName: {
        type: String
    },

    // Display order
    order: {
        type: Number,
        default: 0
    },

    // Whether this preset is active/available
    isActive: {
        type: Boolean,
        default: true
    },

    // Whether this is a system preset (cannot be deleted)
    isSystem: {
        type: Boolean,
        default: false
    },

    // Category for grouping
    category: {
        type: String,
        default: 'general'
    }
}, {
    timestamps: true
});

// Indexes
presetSchema.index({ type: 1, isActive: 1, order: 1 });
presetSchema.index({ identifier: 1 }, { unique: true });

// Static method to find active presets by type
presetSchema.statics.findByType = function (type) {
    return this.find({ type, isActive: true })
        .sort({ order: 1, name: 1 });
};

// Static method to get preset by identifier
presetSchema.statics.findByIdentifier = function (identifier) {
    return this.findOne({ identifier, isActive: true });
};

// Seed default presets
presetSchema.statics.seedDefaults = async function () {
    const defaultPoses = [
        {
            name: 'Standing Relaxed',
            type: 'pose',
            identifier: 'standing_relaxed',
            description: 'Natural standing pose with arms at sides',
            order: 1,
            isSystem: true,
            data: { preset_name: 'standing_relaxed' }
        },
        {
            name: 'Hands Front',
            type: 'pose',
            identifier: 'standing_hands_front',
            description: 'Hands clasped in front of body',
            order: 2,
            isSystem: true,
            data: { preset_name: 'standing_hands_front' }
        },
        {
            name: 'Arms Wide',
            type: 'pose',
            identifier: 'standing_arms_wide',
            description: 'Arms slightly away from body',
            order: 3,
            isSystem: true,
            data: { preset_name: 'standing_arms_wide' }
        },
        {
            name: 'Slight Turn Left',
            type: 'pose',
            identifier: 'slight_turn_left',
            description: 'Body rotated 15 degrees left',
            order: 4,
            isSystem: true,
            data: { preset_name: 'slight_turn_left' }
        },
        {
            name: 'Slight Turn Right',
            type: 'pose',
            identifier: 'slight_turn_right',
            description: 'Body rotated 15 degrees right',
            order: 5,
            isSystem: true,
            data: { preset_name: 'slight_turn_right' }
        },
        {
            name: 'Hands on Hips',
            type: 'pose',
            identifier: 'hands_on_hips',
            description: 'Confident pose with hands on hips',
            order: 6,
            isSystem: true,
            data: { preset_name: 'hands_on_hips' }
        },
        {
            name: 'Elegant Stance',
            type: 'pose',
            identifier: 'elegant_stance',
            description: 'Elegant pose with slight body curve',
            order: 7,
            isSystem: true,
            data: { preset_name: 'elegant_stance' }
        }
    ];

    const defaultDrapes = [
        {
            name: 'Over Shoulder',
            type: 'drape',
            identifier: 'over_shoulder',
            description: 'Dupatta draped over one shoulder',
            shapeKeyName: 'drape_shoulder',
            order: 1,
            isSystem: true,
            data: { shape_key: 'drape_shoulder' }
        },
        {
            name: 'Over Both Shoulders',
            type: 'drape',
            identifier: 'over_both_shoulders',
            description: 'Dupatta draped over both shoulders',
            shapeKeyName: 'drape_both',
            order: 2,
            isSystem: true,
            data: { shape_key: 'drape_both' }
        },
        {
            name: 'Wrapped',
            type: 'drape',
            identifier: 'wrapped',
            description: 'Dupatta wrapped around arms',
            shapeKeyName: 'drape_wrapped',
            order: 3,
            isSystem: true,
            data: { shape_key: 'drape_wrapped' }
        },
        {
            name: 'Flowing',
            type: 'drape',
            identifier: 'flowing',
            description: 'Dupatta flowing behind',
            shapeKeyName: 'drape_flowing',
            order: 4,
            isSystem: true,
            data: { shape_key: 'drape_flowing' }
        },
        {
            name: 'Over Head',
            type: 'drape',
            identifier: 'over_head',
            description: 'Dupatta covering head (formal)',
            shapeKeyName: 'drape_head',
            order: 5,
            isSystem: true,
            data: { shape_key: 'drape_head' }
        }
    ];

    const allPresets = [...defaultPoses, ...defaultDrapes];

    for (const preset of allPresets) {
        await this.findOneAndUpdate(
            { identifier: preset.identifier },
            preset,
            { upsert: true, new: true }
        );
    }

    console.log(`✅ Seeded ${allPresets.length} default presets`);
};

const Preset = mongoose.model('Preset', presetSchema);

module.exports = Preset;
