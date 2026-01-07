# Limitations & Constraints

Technical realities and constraints of the 3D Fashion Model System.

---

## Cloth Physics Limitations

### What This System DOES NOT Do

| Feature | Reality |
|---------|---------|
| ❌ Real-time cloth simulation | Cloth physics require baking and are computationally expensive |
| ❌ Automatic garment fitting | Outfit geometry is fixed; won't auto-fit different body shapes |
| ❌ Dynamic wind effects | Would require physics simulation per render |
| ❌ Natural fabric draping on-the-fly | Drape variations are pre-modeled as shape keys |

### What This System DOES

| Feature | Implementation |
|---------|---------------|
| ✅ Pre-baked drape variations | Shape keys for 5+ dupatta positions |
| ✅ Pose-accurate deformation | Outfit rigged to armature, moves with poses |
| ✅ Static but realistic folds | Sculpted folds in geometry |
| ✅ Consistent, repeatable renders | Same input = same output |

---

## Rendering Performance

### Time Estimates (per render)

| Engine | Resolution | Samples | Time (GPU) | Time (CPU) |
|--------|------------|---------|------------|------------|
| Cycles | 1080x1920 | 128 | 30-60 sec | 2-5 min |
| Cycles | 1080x1920 | 256 | 60-120 sec | 5-10 min |
| EEVEE | 1080x1920 | 64 | 2-5 sec | 5-10 sec |

### Video Rendering

| Type | Duration | Frames (24fps) | Cycles Time | EEVEE Time |
|------|----------|----------------|-------------|------------|
| Turntable | 5 sec | 120 frames | 1-2 hours | 5-10 min |
| Turntable | 8 sec | 192 frames | 2-4 hours | 8-15 min |

> **Recommendation**: Use EEVEE for previews, Cycles for final production renders.

---

## Pose Limitations

### Supported Poses

Only pre-defined poses are available:
- Standing variations (6-8 presets)
- Arm position changes
- Slight body rotations (±30°)
- Head tilts

### NOT Supported

- Sitting poses (would require different outfit geometry)
- Walking animation (cloth would clip)
- Extreme arm positions (>90° lifting)
- Complex dance moves

---

## Texture Requirements

### Minimum Quality

| Garment | Min Resolution | Recommended |
|---------|---------------|-------------|
| Kameez | 2048x2048 | 4096x4096 |
| Trouser | 1024x1024 | 2048x2048 |
| Dupatta | 2048x1024 | 4096x2048 |

### Texture Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| Blurry output | Low-res texture | Use 4K+ images |
| Seam visibility | Poor UV layout | Seamless textures or better UVs |
| Color mismatch | sRGB vs Linear | Use sRGB textures |
| Pattern distortion | UV stretching | Check UV layout |

---

## System Constraints

### Concurrency

- **One Blender instance per render job** (not thread-safe)
- **Queue-based processing** for multiple requests
- **Recommended: Max 2-4 concurrent jobs** per server

### Storage

| Asset Type | Typical Size |
|------------|--------------|
| Texture (4K) | 20-50 MB |
| Rendered image | 2-5 MB |
| Rendered video (8 sec) | 15-30 MB |
| Base .blend file | 50-100 MB |

### Memory

- **Minimum RAM**: 8 GB
- **Recommended**: 16 GB
- **GPU VRAM**: 4 GB minimum, 8 GB recommended

---

## Output Quality Constraints

### Instagram Optimization

| Spec | Requirement | Our Output |
|------|-------------|-----------|
| Image ratio | 4:5 or 9:16 | ✅ 1080x1920 (9:16) |
| Image size | <30 MB | ✅ ~3 MB PNG |
| Video ratio | 9:16 | ✅ Vertical |
| Video length | 3-60 sec | ✅ 5-8 sec |
| Video size | <4 GB | ✅ ~20 MB |

### Quality Trade-offs

| Setting | Quality | Render Time |
|---------|---------|-------------|
| Cycles 256 samples | Professional | Slow |
| Cycles 128 samples | Good | Moderate |
| EEVEE 64 samples | Acceptable | Fast |
| EEVEE 32 samples | Preview only | Very fast |

---

## What Requires Manual Work

| Task | Automation Level |
|------|-----------------|
| Initial model creation | ❌ Manual (3D artist) |
| Outfit geometry | ❌ Manual (3D artist) |
| Shape key creation | ❌ Manual (3D artist) |
| Pose preset creation | ⚠️ Semi-manual |
| Texture upload | ✅ Automated |
| Texture mapping | ✅ Automated |
| Color application | ✅ Automated |
| Rendering | ✅ Automated |
| Video generation | ✅ Automated |

---

## Scaling Limitations

### Single Server

- 2-4 concurrent renders maximum
- ~100 renders per hour (EEVEE)
- ~20 renders per hour (Cycles)

### Multi-Server (Future)

- Horizontal scaling via render farm
- Redis-based job distribution
- Each server needs Blender installed

---

## Browser/Frontend Limitations

- **No real-time 3D preview** (would require WebGL viewer)
- **Preview is rendered image** (not interactive)
- **Upload size limit**: Usually 50-100 MB per texture

---

## Legal/Commercial Notes

- MakeHuman models: Free for commercial use (CC0)
- DAZ models: Check license terms
- Custom textures: Ensure you have rights
- Rendered output: Owned by you
