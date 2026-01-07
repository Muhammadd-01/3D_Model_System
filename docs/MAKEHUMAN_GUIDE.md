# MakeHuman Mannequin Generation Guide

Step-by-step guide to create 3 female mannequin variations for the 3D Fashion Model System.

---

## Prerequisites

- **MakeHuman** 1.2.0+ installed ([Download](http://www.makehumancommunity.org/))
- **MakeHuman Blender Plugin** (MPFB2 recommended)

---

## Body Type Specifications

### Model 1: Slim (`mannequin_slim`)

| Parameter | Location | Value |
|-----------|----------|-------|
| **Gender** | Main → Gender | 1.0 (Female) |
| **Age** | Main → Age | 0.45 (25 years) |
| **Weight** | Main → Weight | 0.30 |
| **Muscle** | Main → Muscle | 0.35 |
| **Height** | Main → Height | 0.45 (≈162cm / 5'4") |
| **Proportions** | Main → Proportions | 0.50 |
| **Breast Size** | Torso → Breast Size | 0.35 |
| **Breast Firmness** | Torso → Breast Firmness | 0.70 |
| **Waist** | Torso → Waist | 0.25 |
| **Hip Width** | Torso → Hip Width | 0.35 |
| **Stomach** | Torso → Stomach | 0.15 |

### Model 2: Average (`mannequin_regular`)

| Parameter | Location | Value |
|-----------|----------|-------|
| **Gender** | Main → Gender | 1.0 (Female) |
| **Age** | Main → Age | 0.45 (25 years) |
| **Weight** | Main → Weight | 0.50 |
| **Muscle** | Main → Muscle | 0.45 |
| **Height** | Main → Height | 0.48 (≈165cm / 5'5") |
| **Proportions** | Main → Proportions | 0.50 |
| **Breast Size** | Torso → Breast Size | 0.50 |
| **Breast Firmness** | Torso → Breast Firmness | 0.65 |
| **Waist** | Torso → Waist | 0.45 |
| **Hip Width** | Torso → Hip Width | 0.50 |
| **Stomach** | Torso → Stomach | 0.35 |

### Model 3: Curvy (`mannequin_curvy`)

| Parameter | Location | Value |
|-----------|----------|-------|
| **Gender** | Main → Gender | 1.0 (Female) |
| **Age** | Main → Age | 0.45 (25 years) |
| **Weight** | Main → Weight | 0.60 |
| **Muscle** | Main → Muscle | 0.40 |
| **Height** | Main → Height | 0.50 (≈167cm / 5'6") |
| **Proportions** | Main → Proportions | 0.55 |
| **Breast Size** | Torso → Breast Size | 0.65 |
| **Breast Firmness** | Torso → Breast Firmness | 0.60 |
| **Waist** | Torso → Waist | 0.50 |
| **Hip Width** | Torso → Hip Width | 0.70 |
| **Stomach** | Torso → Stomach | 0.45 |

---

## Common Settings (All Models)

### Pose
- **Pose** → Select: `a-pose` or `t-pose`
- Keep neutral standing position

### Face (Minimal Detail)
- Use default face
- No expression needed
- Eyes closed option if available

### Skeleton
- **Skeleton** → Select: `Default` or `Game Engine`
- Ensure full IK compatibility

---

## Export Settings

### In MakeHuman:

1. **File** → **Export**
2. Select format: **FBX** (recommended) or **DAE**

### FBX Export Options:
```
Scale: 1.0
Units: Meters
Export Skeleton: ✓ Yes
Binary FBX: ✓ Yes (smaller file)
Blender Compatible: ✓ Yes
```

### Naming Convention:
```
mannequin_slim.fbx
mannequin_regular.fbx
mannequin_curvy.fbx
```

---

## Blender Import Instructions

### Step 1: Import FBX

```python
# Or via menu: File → Import → FBX
import bpy
bpy.ops.import_scene.fbx(filepath="path/to/mannequin_slim.fbx")
```

### Step 2: Post-Import Cleanup

1. **Apply Transforms**:
   - Select mesh → `Ctrl+A` → Apply All Transforms

2. **Rename Objects**:
   ```
   Body mesh: Body_Slim (or Body_Regular, Body_Curvy)
   Armature: Armature_Slim (etc.)
   ```

3. **Check Scale**:
   - Height should be ~1.62-1.67 meters
   - If wrong, scale and apply transforms

4. **Verify Skeleton**:
   - Enter Pose Mode
   - Test key bones move correctly

### Step 3: Save

Save as: `mannequin_slim_base.blend`

---

## Automation Script (Apply All Three)

Save this as `import_all_mannequins.py`:

```python
import bpy
import os

# Paths to exported FBX files
MANNEQUIN_DIR = "C:/path/to/makehuman/exports/"
MANNEQUINS = ["mannequin_slim", "mannequin_regular", "mannequin_curvy"]

for name in MANNEQUINS:
    # Clear scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    
    # Import
    fbx_path = os.path.join(MANNEQUIN_DIR, f"{name}.fbx")
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    
    # Rename
    for obj in bpy.context.selected_objects:
        if obj.type == 'MESH':
            obj.name = f"Body_{name.split('_')[1].capitalize()}"
        elif obj.type == 'ARMATURE':
            obj.name = f"Armature_{name.split('_')[1].capitalize()}"
    
    # Apply transforms
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    # Save
    output_path = os.path.join(MANNEQUIN_DIR, f"{name}_base.blend")
    bpy.ops.wm.save_as_mainfile(filepath=output_path)
    print(f"Saved: {output_path}")
```

---

## Verification Checklist

For each exported mannequin:

- [ ] Height is 162-167cm
- [ ] Neutral standing pose
- [ ] Skeleton imports correctly
- [ ] All bones move in Pose Mode
- [ ] No mesh errors or holes
- [ ] Scale is in meters
- [ ] File size is reasonable (<50MB)
