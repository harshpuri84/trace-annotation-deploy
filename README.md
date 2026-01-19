# Trace Annotation System - Deployment Package

## Quick Start

### 1. Install Dependencies
```bash
./install.sh
```

### 2. Start Backend
```bash
./start.sh
```

Backend will start on: **http://localhost:8000**

API documentation: **http://localhost:8000/docs**

### 3. Use the System

#### Option A: With React Frontend
If you have the React frontend, configure it to point to:
```
http://localhost:8000
```

#### Option B: Direct API Access
Use the REST API directly:

```bash
# List all traces
curl http://localhost:8000/api/traces

# Get annotations
curl http://localhost:8000/api/annotations

# Get statistics
curl http://localhost:8000/api/annotations/stats
```

## Dataset

This deployment includes:
- **20 sample traces** (reduced from full dataset)
- Sample annotations file
- Full API functionality

## API Endpoints

- `GET  /api/traces` - List all traces
- `GET  /api/traces/{id}` - Get specific trace
- `GET  /api/annotations` - Get all annotations
- `GET  /api/annotations/{id}` - Get specific annotation
- `POST /api/annotations/{id}` - Save annotation
- `GET  /api/annotations/stats` - Get statistics

## Documentation

See `docs/` directory for full documentation:
- `TRACE_ANNOTATION_README.md` - Quick start guide
- `TRACE_ANNOTATION_GUIDE.md` - Comprehensive guide
- `TRACE_ANNOTATION_FEATURES.md` - Feature list

## Data Storage

Annotations are stored in: `data/annotations.json`

Traces are in: `data/traces/`

## Requirements

- Python 3.8+
- pip

## Troubleshooting

**Port already in use:**
```bash
lsof -ti:8000 | xargs kill -9
```

**Missing dependencies:**
```bash
pip3 install -r requirements.txt
```
