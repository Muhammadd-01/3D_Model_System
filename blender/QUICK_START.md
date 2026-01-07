# Quick Start - Model Setup Scripts

Run these scripts in order to set up your 3D fashion model system from scratch.

---

## Step 1: Export Mannequin from MakeHuman

See `docs/MAKEHUMAN_GUIDE.md` for parameter values.

1. Open MakeHuman
2. Set parameters for "Regular" body type
3. Export as FBX with skeleton

---

## Step 2: Import into Blender

```
File → Import → FBX → mannequin_regular.fbx
```

Rename:
- Mesh to: `Body`
- Armature to: `Armature`

---

## Step 3: Generate Outfit

In Blender, open Text Editor:

```
File → Open → blender/scripts/create_outfit.py
Alt+P (Run Script)
```

This creates:
- Kameez (long shirt)
- Trouser (pants)
- Dupatta (shawl)

---

## Step 4: Create Dupatta Shape Keys

```
File → Open → blender/scripts/create_dupatta_shapekeys.py
Alt+P (Run Script)
```

Creates 5 drape variations as shape keys.

---

## Step 5: Save Base File

```
File → Save As → blender/assets/models/mannequin_base.blend
```

---

## Step 6 (Optional): Create Body Variations

```
File → Open → blender/scripts/create_body_variations.py
Alt+P (Run Script)
```

Creates:
- `base_model_slim.blend`
- `base_model_regular.blend`
- `base_model_curvy.blend`

---

## Step 7: Enable Interactive Designer Panel

```
File → Open → blender/scripts/interactive_designer.py
Alt+P (Run Script)
```

Access via: **3D View → Sidebar (N) → Fashion tab**

Features:
- Change textures via file browser
- Color pickers for each garment
- Pose presets
- Drape presets
- Quick render button

---

## Script Summary

| Script | Purpose |
|--------|---------|
| `create_outfit.py` | Auto-generates kameez, trouser, dupatta |
| `create_dupatta_shapekeys.py` | Adds 5 drape shape keys |
| `create_body_variations.py` | Creates slim/regular/curvy files |
| `interactive_designer.py` | Blender UI panel for customization |
| `render_engine.py` | Command-line rendering |
| `texture_manager.py` | Texture swapping |
| `color_manager.py` | Color overlay |
| `pose_manager.py` | Pose application |
| `drape_manager.py` | Drape control |
| `video_renderer.py` | Turntable videos |

---

## Next Steps

After setup:
1. Adjust outfit geometry to fit mannequin
2. Upload fabric textures via React dashboard
3. Generate renders via API or dashboard
