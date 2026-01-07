# 3D Fashion Model System - Complete User Guide

Welcome to the 3D Fashion Model Rendering System! This guide will help you understand, set up, and operate the complete system for generating professional 3D renders of Pakistani 3-piece outfits.

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
4. [Blender Setup](#blender-setup)
5. [Running the System](#running-the-system)
6. [Using the Dashboard](#using-the-dashboard)
7. [Understanding the Workflow](#understanding-the-workflow)
8. [Troubleshooting](#troubleshooting)
9. [FAQ](#faq)

---

## System Overview

This system enables you to:
- Upload fabric texture images for kameez, trouser, and dupatta
- Apply color tints/overlays to each garment
- Select from predefined poses and dupatta drape positions
- Generate high-quality image or video renders
- Download renders for Instagram/commercial use

### Architecture Summary

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   React     │────▶│   Express   │────▶│   Blender   │
│  Dashboard  │◀────│    API      │◀────│   Python    │
└─────────────┘     └──────┬──────┘     └─────────────┘
                           │
                    ┌──────▼──────┐
                    │   MongoDB   │
                    │   + Redis   │
                    └─────────────┘
```

---

## Prerequisites

Before starting, ensure you have:

### Software Requirements

| Software | Version | Purpose |
|----------|---------|---------|
| **Node.js** | 18.0+ | Backend & frontend |
| **MongoDB** | 6.0+ | Database |
| **Redis** | 7.0+ | Job queue |
| **Blender** | 4.0+ | 3D rendering |

### Recommended Hardware

- **CPU**: 8+ cores for faster Blender rendering
- **RAM**: 16GB minimum, 32GB recommended
- **GPU**: NVIDIA RTX 3060+ for GPU rendering (optional but faster)
- **Storage**: 50GB+ free space for assets and renders

---

## Installation

### Step 1: Clone/Download the Project

Navigate to your project directory:
```
3D_Model_System/
├── blender/
├── client/
├── docs/
└── server/
```

### Step 2: Install Backend Dependencies

```bash
cd server
npm install
```

### Step 3: Configure Environment

Copy the example environment file and edit it:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```env
# Database
MONGODB_URI=mongodb://localhost:27017/3d-fashion-system

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Server
PORT=5000

# Blender - UPDATE THIS PATH
BLENDER_PATH=C:/Program Files/Blender Foundation/Blender 4.0/blender.exe
```

> ⚠️ **Important**: Update `BLENDER_PATH` to match your Blender installation!

### Step 4: Install Frontend Dependencies

```bash
cd ../client
npm install
```

### Step 5: Seed Default Presets

Start the server once to seed presets:

```bash
cd ../server
npm run dev
```

The server will automatically create default pose and drape presets.

---

## Blender Setup

### Step 1: Obtain Base Assets

You need:
1. **Female mannequin model** - Get from [MakeHuman](http://www.makehumancommunity.org/)
2. **Outfit geometry** - Model the 3-piece outfit to fit the mannequin

> 📖 See `docs/BLENDER_SETUP.md` for detailed modeling instructions.

### Step 2: Prepare the .blend File

1. Open Blender
2. Import/create your mannequin
3. Model/import the outfit (kameez, trouser, dupatta)
4. Set up armature rig for posing
5. Create materials with proper node structure:
   - `MAT_Kameez`
   - `MAT_Trouser`
   - `MAT_Dupatta`
6. Each material needs an `Image Texture` node named `fabric_texture`
7. Add shape keys to dupatta for drape variations
8. Save as `blender/assets/models/mannequin_base.blend`

### Step 3: Verify Material Setup

Each material should have this node structure:
```
[Image Texture: "fabric_texture"] → [Mix RGB: "color_overlay"] → [Principled BSDF] → [Output]
```

### Step 4: Create Pose Presets

In Pose Mode, create poses matching the built-in presets:
- standing_relaxed
- standing_hands_front
- standing_arms_wide
- slight_turn_left
- slight_turn_right
- hands_on_hips
- elegant_stance

---

## Running the System

### Option A: Development Mode

**Terminal 1 - Start MongoDB:**
```bash
mongod
```

**Terminal 2 - Start Redis:**
```bash
redis-server
```

**Terminal 3 - Start Backend:**
```bash
cd server
npm run dev
```

**Terminal 4 - Start Frontend:**
```bash
cd client
npm run dev
```

Access the dashboard at: **http://localhost:5173**

### Option B: Production Mode

```bash
# Build frontend
cd client
npm run build

# Start server (serves both API and static files)
cd ../server
npm start
```

---

## Using the Dashboard

### Main Dashboard (Create Render)

The dashboard is divided into sections:

#### 1. Fabric Textures
- Upload PNG/JPG/WebP images for each garment
- Recommended: 4K (4096×4096) resolution
- Click the dropzone or drag-and-drop files

#### 2. Color Overlay
- Click the color swatch to open the picker
- Use the spectrum selector or enter a hex code
- White (#FFFFFF) = no tint
- Colors multiply with the texture

#### 3. Model Pose
- Click a pose preset to select it
- Options: Standing Relaxed, Hands Front, Arms Wide, etc.
- Each pose adjusts the armature bones

#### 4. Dupatta Drape
- Select how the dupatta should be positioned
- Options: Over Shoulder, Wrapped, Flowing, etc.
- Uses shape keys in Blender

#### 5. Render Settings
- **Output Type**: Image (single frame) or Video (turntable)
- **Quality**: Preview (fast), Medium, High (slow but best)

#### 6. Generate Render
- Click the purple button to submit the job
- Progress appears in the preview panel
- Download when complete

### Gallery Page

- View all previous renders
- Filter by status (Complete, Processing, Failed)
- Download completed renders
- Delete unwanted renders

---

## Understanding the Workflow

### What Happens When You Click "Generate Render"

1. **Frontend** sends render config to API
2. **API** validates textures and presets exist
3. **Job** is created in MongoDB
4. **Job** is added to Bull/Redis queue
5. **Worker** picks up the job
6. **Blender** spawns in background mode
7. **Python script** applies textures, colors, pose, drape
8. **Render** executes (30 sec - 5 min depending on quality)
9. **Output** saved to `blender/output/`
10. **API** updates job status
11. **WebSocket** notifies frontend
12. **Preview** appears in dashboard

### Render Times (Approximate)

| Type | Quality | Engine | Time |
|------|---------|--------|------|
| Image | Preview | EEVEE | 2-5 sec |
| Image | Medium | EEVEE | 5-10 sec |
| Image | High | Cycles | 30-60 sec |
| Video (5 sec) | Preview | EEVEE | 2-5 min |
| Video (5 sec) | High | Cycles | 1-2 hours |

---

## Troubleshooting

### "Blender not found"

**Cause**: Incorrect Blender path in `.env`

**Fix**: 
1. Find your Blender installation path
2. Update `BLENDER_PATH` in `.env`:
   ```env
   BLENDER_PATH=C:/Program Files/Blender Foundation/Blender 4.0/blender.exe
   ```

### "Material not found: MAT_Kameez"

**Cause**: Material names don't match the expected names

**Fix**: In Blender, rename materials to exactly:
- `MAT_Kameez`
- `MAT_Trouser`
- `MAT_Dupatta`

### "Shape key not found: drape_shoulder"

**Cause**: Missing shape keys on dupatta mesh

**Fix**: Create shape keys in Blender:
1. Select dupatta mesh
2. Object Data Properties → Shape Keys
3. Add keys: `drape_shoulder`, `drape_both`, `drape_wrapped`, etc.

### "Render timeout exceeded"

**Cause**: Render taking too long (>10 minutes)

**Fix**: 
1. Reduce quality to "Preview" or "Medium"
2. Use EEVEE instead of Cycles
3. Increase `RENDER_TIMEOUT` in `.env`

### "MongoDB connection refused"

**Cause**: MongoDB not running

**Fix**: Start MongoDB:
```bash
# Windows
net start MongoDB

# macOS/Linux
mongod
```

### "Redis connection failed"

**Cause**: Redis not running

**Fix**: Start Redis:
```bash
redis-server
```

---

## FAQ

### Q: Can I use different body shapes?

**A**: The base mannequin is fixed. To use different body shapes, you would need to:
1. Model a new mannequin
2. Re-fit the outfit to that mannequin
3. Save as a new .blend file

### Q: Can the system simulate cloth physics?

**A**: No. Cloth physics are computationally expensive and unpredictable. Instead, we use pre-baked shape keys for different drape positions.

### Q: How many renders can I queue?

**A**: By default, 50 jobs can be queued. Adjust `maxQueue` in `server/src/routes/renders.js`.

### Q: Can I add more poses?

**A**: Yes! 
1. Create the pose in Blender
2. Export bone rotations to JSON
3. Add to `blender/scripts/pose_manager.py` BUILT_IN_POSES
4. Add to MongoDB presets

### Q: What image formats work for textures?

**A**: PNG, JPG, and WebP up to 50MB.

### Q: Can I render on a remote server?

**A**: Yes. Install Blender on the server and configure paths accordingly. For cloud deployments, consider:
- GPU-enabled VMs for Cycles rendering
- Docker with Blender installed

### Q: Why is my video render so slow?

**A**: Video renders = many frames × single frame time. For faster videos:
1. Use EEVEE engine
2. Use "Preview" quality
3. Reduce video duration

---

## Quick Reference

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/textures` | Upload texture |
| GET | `/api/textures` | List textures |
| GET | `/api/presets/poses` | Get pose presets |
| GET | `/api/presets/drapes` | Get drape presets |
| POST | `/api/renders` | Create render job |
| GET | `/api/renders/:id` | Get job status |

### Key File Locations

| File | Purpose |
|------|---------|
| `blender/assets/models/mannequin_base.blend` | Main Blender project |
| `blender/scripts/render_engine.py` | Blender automation |
| `server/src/app.js` | Express server entry |
| `client/src/pages/Dashboard.jsx` | Main UI |

### Environment Variables

| Variable | Description |
|----------|-------------|
| `BLENDER_PATH` | Path to Blender executable |
| `MONGODB_URI` | MongoDB connection string |
| `REDIS_HOST` | Redis server host |
| `MAX_CONCURRENT_RENDERS` | Parallel render limit |
| `RENDER_TIMEOUT` | Max render time (ms) |

---

## Support

For issues:
1. Check the troubleshooting section above
2. Review `docs/LIMITATIONS.md` for known constraints
3. Check server logs for error details

---

**Happy Rendering! 🎨**
