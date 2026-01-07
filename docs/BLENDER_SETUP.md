# Blender Setup Guide - 3D Fashion Model System

Complete step-by-step guide for preparing Blender assets for the Pakistani 3-piece outfit rendering system.

---

## Prerequisites

- **Blender 4.0+** (LTS recommended)
- **Python 3.10+** (bundled with Blender)
- Basic knowledge of Blender interface
- 8GB+ RAM recommended
- GPU with 4GB+ VRAM for Cycles rendering

---

## Step 1: Base Female Mannequin

### Option A: MakeHuman (Recommended - Free)

1. Download MakeHuman from [makehuman.org](http://www.makehumancommunity.org/)
2. Create a female figure:
   - Set gender: Female
   - Adjust proportions for South Asian body type
   - Keep A-pose for rigging
3. Export as FBX:
   - Scale: Meters
   - Include skeleton
   - No expressions needed
4. Import into Blender:
   ```
   File → Import → FBX
   ```

### Option B: DAZ3D (Commercial)

1. Use Genesis 8 Female
2. Apply South Asian skin texture
3. Export via DAZ-Blender bridge

### Option C: Custom Sculpt

1. Start from Blender's default female mesh
2. Sculpt to desired proportions
3. Retopologize for clean mesh

### Mannequin Requirements
- **Poly count**: 10,000-50,000 faces
- **T-pose or A-pose** for rigging
- **Clean topology** around joints
- **UV mapped** for skin texture (optional)

---

## Step 2: Outfit Modeling Strategy

### 2.1 Kameez (Long Shirt)

```
Modeling Approach:
├── Start with body duplicate
├── Offset outward by 1-2cm (Solidify modifier)
├── Delete legs below knee
├── Model collar, sleeves, hem details
├── Add edge loops for natural folds
└── Apply modifiers, clean topology
```

**Key Points:**
- Model in relaxed pose matching mannequin
- Add geometric folds (not simulated)
- Ensure proper thickness for rendering
- Keep separate from body mesh

### 2.2 Trouser (Shalwar/Churidar)

```
Modeling Approach:
├── Duplicate legs from body
├── Offset outward for loose fit
├── Model waistband
├── Add cuff details
├── Sculpt natural fabric folds
└── Keep as separate object
```

**Fit Variations:**
- Shalwar: Loose, gathered at ankles
- Churidar: Fitted with folds at ankles
- Palazzo: Wide-leg, flowing

### 2.3 Dupatta (Scarf)

```
Modeling Approach:
├── Create rectangle plane (2m x 0.5m)
├── Subdivide for detail
├── Model multiple drape variations as SHAPE KEYS
├── Each shape key = one drape style
└── Blend between shapes via Python
```

**Drape Variations (Shape Keys):**
| Key Name | Description |
|----------|-------------|
| `drape_shoulder` | Over one shoulder |
| `drape_both` | Over both shoulders |
| `drape_wrapped` | Wrapped around arms |
| `drape_flowing` | Flowing behind |
| `drape_head` | Over head (formal) |

---

## Step 3: Rigging Approach

### 3.1 Armature Setup

```python
# Bone hierarchy (simplified)
root
├── spine
│   ├── spine.001
│   ├── spine.002
│   └── spine.003 (chest)
│       ├── neck
│       │   └── head
│       ├── shoulder.L
│       │   └── upper_arm.L
│       │       └── forearm.L
│       │           └── hand.L
│       └── shoulder.R
│           └── upper_arm.R
│               └── forearm.R
│                   └── hand.R
├── pelvis
│   ├── thigh.L
│   │   └── shin.L
│   │       └── foot.L
│   └── thigh.R
│       └── shin.R
│           └── foot.R
```

### 3.2 IK Setup (Inverse Kinematics)

Add IK constraints for natural posing:

```
Arms:
- IK target: hand_ik.L, hand_ik.R
- Chain length: 2 (upper_arm → forearm)
- Pole target: elbow_target.L, elbow_target.R

Legs:
- IK target: foot_ik.L, foot_ik.R
- Chain length: 2 (thigh → shin)
- Pole target: knee_target.L, knee_target.R
```

### 3.3 Pose Library

Create and save poses as JSON-exportable data:

| Pose Name | Description | Bone Rotations |
|-----------|-------------|----------------|
| `standing_relaxed` | Arms at sides | Default |
| `standing_hands_front` | Hands clasped front | +15° shoulders |
| `standing_arms_wide` | Arms away from body | +45° shoulders |
| `slight_turn_left` | Body rotated 15° left | Root rotation |
| `slight_turn_right` | Body rotated 15° right | Root rotation |
| `hands_on_hips` | Confident pose | Complex arm rotation |

### 3.4 Outfit Rigging

**Method: Armature Deform with Automatic Weights**

1. Select outfit mesh
2. Shift+Select armature
3. `Ctrl+P` → Armature Deform → With Automatic Weights
4. Test pose, adjust weights if needed

---

## Step 4: UV Unwrapping

### 4.1 UV Strategy per Garment

```
Kameez UV Layout:
┌─────────────────────────────────┐
│  ┌───────┐    ┌───────┐         │
│  │ FRONT │    │ BACK  │         │
│  │       │    │       │         │
│  └───────┘    └───────┘         │
│  ┌────┐ ┌────┐  ┌──────────┐   │
│  │L.SL│ │R.SL│  │ COLLAR   │   │
│  └────┘ └────┘  └──────────┘   │
└─────────────────────────────────┘
```

### 4.2 Unwrapping Steps

1. Select mesh in Edit Mode
2. Mark seams at natural garment edges:
   - Side seams
   - Shoulder seams
   - Sleeve seams
3. `U` → Unwrap
4. Arrange islands in UV Editor
5. Pack islands: `Ctrl+P`

### 4.3 Texture Resolution

| Garment | Recommended Resolution |
|---------|----------------------|
| Kameez | 4096 x 4096 |
| Trouser | 2048 x 2048 |
| Dupatta | 4096 x 2048 |

---

## Step 5: Material Slot Preparation

### 5.1 Node Setup (Principled BSDF)

Each garment needs this material node structure:

```
[Image Texture] ──→ [Mix RGB (Multiply)] ──→ [Principled BSDF] ──→ [Material Output]
       ↑                    ↑
   Fabric Image      Color Tint Input
```

### 5.2 Creating Materials

```python
# Material names (must match in Python scripts)
materials = {
    "kameez_fabric": "MAT_Kameez",
    "trouser_fabric": "MAT_Trouser", 
    "dupatta_fabric": "MAT_Dupatta"
}
```

### 5.3 Node Configuration

For each material:

1. **Image Texture Node**
   - Name: `fabric_texture`
   - Image: Leave empty (set by script)

2. **Mix RGB Node**
   - Name: `color_overlay`
   - Blend Type: Multiply
   - Factor: 0.5 (adjustable)
   - Color2: White (tint color input)

3. **Principled BSDF**
   - Roughness: 0.7-0.9 (fabric look)
   - Specular: 0.1-0.3
   - Sheen: 0.3 (for silk fabrics)

### 5.4 Blender Python Access Names

```python
# How scripts will access these nodes
material = bpy.data.materials["MAT_Kameez"]
nodes = material.node_tree.nodes
texture_node = nodes["fabric_texture"]
color_node = nodes["color_overlay"]
```

---

## Step 6: Scene Setup

### 6.1 Camera Configuration

```python
# Turntable camera setup
camera_config = {
    "location": (0, -4, 1.5),  # 4m away, slightly above center
    "rotation": (80°, 0°, 0°),  # Looking at model
    "focal_length": 85,  # Portrait lens
    "sensor_size": 36  # Full frame
}
```

### 6.2 Lighting Setup

**Three-Point Lighting:**

| Light | Type | Position | Intensity |
|-------|------|----------|-----------|
| Key | Area | Front-left, 45° up | 1000W |
| Fill | Area | Front-right | 500W |
| Rim | Spot | Behind, high | 800W |

**Optional: HDRI Environment**
- Use studio HDRI for realistic reflections
- Place in `blender/assets/hdri/`

### 6.3 Render Settings

```python
render_settings = {
    "engine": "CYCLES",  # or "BLENDER_EEVEE"
    "samples": 128,  # 256 for final
    "resolution_x": 1080,
    "resolution_y": 1920,  # Portrait for Instagram
    "file_format": "PNG",
    "color_depth": 16
}
```

---

## Step 7: Save Base File

### Final Checklist

- [ ] Mannequin imported and posed
- [ ] Kameez modeled and UV mapped
- [ ] Trouser modeled and UV mapped
- [ ] Dupatta modeled with shape keys
- [ ] Armature created with IK
- [ ] All meshes rigged to armature
- [ ] Materials created with node structure
- [ ] Camera positioned
- [ ] Lights configured
- [ ] Scene saved as `mannequin_base.blend`

### File Locations

```
blender/
├── assets/
│   └── models/
│       └── mannequin_base.blend  ← SAVE HERE
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Clothing clips through body | Increase offset, add corrective shape keys |
| UV stretching | Better seam placement, relax UVs |
| Weight painting issues | Use Weight Paint mode to manually adjust |
| Slow render | Reduce samples, use EEVEE for previews |
| Dupatta doesn't drape naturally | Sculpt better shape keys, add more folds |

---

## Next Steps

After completing this setup:
1. Test with sample textures
2. Verify all material nodes are named correctly
3. Run `render_engine.py` to test automation
4. Adjust as needed based on output
