# API Reference

REST API documentation for the 3D Fashion Model Rendering System.

---

## Base URL

```
Development: http://localhost:5000/api
Production: https://your-domain.com/api
```

---

## Authentication

All endpoints require JWT authentication (except health check).

```
Authorization: Bearer <token>
```

---

## Endpoints

### Health Check

```http
GET /health
```

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2026-01-07T10:00:00Z",
  "blender": "available"
}
```

---

### Textures

#### Upload Texture

```http
POST /textures
Content-Type: multipart/form-data
```

**Body:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| file | File | Yes | Image file (PNG, JPG) |
| type | String | Yes | `kameez`, `trouser`, or `dupatta` |
| name | String | No | Display name |

**Response:**
```json
{
  "success": true,
  "data": {
    "_id": "64f1a2b3c4d5e6f7a8b9c0d1",
    "name": "Blue Floral Print",
    "type": "kameez",
    "filename": "64f1a2b3c4d5e6f7a8b9c0d1.png",
    "path": "/assets/textures/uploaded/64f1a2b3c4d5e6f7a8b9c0d1.png",
    "size": 4521984,
    "createdAt": "2026-01-07T10:00:00Z"
  }
}
```

#### List Textures

```http
GET /textures?type=kameez&page=1&limit=20
```

**Query Parameters:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| type | String | all | Filter by type |
| page | Number | 1 | Page number |
| limit | Number | 20 | Items per page |

**Response:**
```json
{
  "success": true,
  "data": [...],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 45,
    "pages": 3
  }
}
```

#### Get Texture

```http
GET /textures/:id
```

#### Delete Texture

```http
DELETE /textures/:id
```

---

### Presets

#### List Pose Presets

```http
GET /presets/poses
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "_id": "pose_001",
      "name": "Standing Relaxed",
      "thumbnail": "/presets/poses/standing_relaxed.jpg",
      "description": "Natural standing pose with arms at sides"
    },
    {
      "_id": "pose_002",
      "name": "Hands Front",
      "thumbnail": "/presets/poses/hands_front.jpg",
      "description": "Hands clasped in front"
    }
  ]
}
```

#### List Drape Presets

```http
GET /presets/drapes
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "_id": "drape_001",
      "name": "Over Shoulder",
      "thumbnail": "/presets/drapes/over_shoulder.jpg",
      "shapeKeyName": "drape_shoulder"
    },
    {
      "_id": "drape_002",
      "name": "Wrapped",
      "thumbnail": "/presets/drapes/wrapped.jpg",
      "shapeKeyName": "drape_wrapped"
    }
  ]
}
```

---

### Render Jobs

#### Create Render Job

```http
POST /renders
Content-Type: application/json
```

**Body:**
```json
{
  "type": "image",
  "config": {
    "textures": {
      "kameez": "64f1a2b3c4d5e6f7a8b9c0d1",
      "trouser": "64f1a2b3c4d5e6f7a8b9c0d2",
      "dupatta": "64f1a2b3c4d5e6f7a8b9c0d3"
    },
    "colors": {
      "kameez": "#FFFFFF",
      "trouser": "#F5F5F5",
      "dupatta": "#FFE4E1"
    },
    "pose": "pose_001",
    "drape": "drape_001",
    "quality": "high"
  }
}
```

**Config Options:**

| Field | Type | Required | Options |
|-------|------|----------|---------|
| type | String | Yes | `image`, `video` |
| textures.kameez | ObjectId | Yes | Texture ID |
| textures.trouser | ObjectId | Yes | Texture ID |
| textures.dupatta | ObjectId | Yes | Texture ID |
| colors.kameez | String | No | Hex color (default: #FFFFFF) |
| colors.trouser | String | No | Hex color |
| colors.dupatta | String | No | Hex color |
| pose | String | Yes | Pose preset ID |
| drape | String | Yes | Drape preset ID |
| quality | String | No | `preview`, `medium`, `high` |

**Response:**
```json
{
  "success": true,
  "data": {
    "_id": "job_12345",
    "status": "queued",
    "position": 3,
    "estimatedTime": 120,
    "createdAt": "2026-01-07T10:00:00Z"
  }
}
```

#### Get Job Status

```http
GET /renders/:id
```

**Response (Queued):**
```json
{
  "success": true,
  "data": {
    "_id": "job_12345",
    "status": "queued",
    "position": 2
  }
}
```

**Response (Processing):**
```json
{
  "success": true,
  "data": {
    "_id": "job_12345",
    "status": "processing",
    "progress": 45,
    "message": "Rendering frame 54/120"
  }
}
```

**Response (Complete):**
```json
{
  "success": true,
  "data": {
    "_id": "job_12345",
    "status": "complete",
    "output": {
      "type": "image",
      "url": "/renders/job_12345.png",
      "size": 3145728,
      "dimensions": {
        "width": 1080,
        "height": 1920
      }
    },
    "renderTime": 45.2,
    "completedAt": "2026-01-07T10:01:00Z"
  }
}
```

**Response (Failed):**
```json
{
  "success": true,
  "data": {
    "_id": "job_12345",
    "status": "failed",
    "error": "Blender process crashed",
    "failedAt": "2026-01-07T10:00:30Z"
  }
}
```

#### List Render Jobs

```http
GET /renders?status=complete&page=1&limit=10
```

#### Cancel Job

```http
DELETE /renders/:id
```

Only works for queued jobs.

---

### WebSocket Events

Connect to: `ws://localhost:5000`

#### Client → Server

**Subscribe to job:**
```json
{
  "event": "subscribe",
  "jobId": "job_12345"
}
```

#### Server → Client

**Progress update:**
```json
{
  "event": "progress",
  "jobId": "job_12345",
  "progress": 45,
  "message": "Rendering frame 54/120"
}
```

**Job complete:**
```json
{
  "event": "complete",
  "jobId": "job_12345",
  "output": {
    "url": "/renders/job_12345.png"
  }
}
```

**Job failed:**
```json
{
  "event": "failed",
  "jobId": "job_12345",
  "error": "Blender process crashed"
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid texture type",
    "details": {
      "field": "type",
      "allowed": ["kameez", "trouser", "dupatta"]
    }
  }
}
```

### Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| VALIDATION_ERROR | 400 | Invalid request data |
| UNAUTHORIZED | 401 | Missing or invalid token |
| NOT_FOUND | 404 | Resource not found |
| FILE_TOO_LARGE | 413 | Upload exceeds limit |
| QUEUE_FULL | 429 | Too many pending jobs |
| BLENDER_UNAVAILABLE | 503 | Blender not accessible |
| INTERNAL_ERROR | 500 | Server error |

---

## Rate Limits

| Endpoint | Limit |
|----------|-------|
| Texture upload | 10/minute |
| Render job create | 5/minute |
| All other endpoints | 100/minute |
