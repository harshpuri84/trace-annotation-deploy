# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

FlowFit Trace Annotation System - A FastAPI-based backend for reviewing and annotating AI coach interactions. This is a deployment package containing a REST API that serves trace data for a separate React frontend annotation interface.

## Common Commands

### Setup and Installation
```bash
# Install dependencies
./install.sh
# OR
pip3 install -r requirements.txt
```

### Running the Server
```bash
# Standard startup
./start.sh

# Manual startup with hot reload (development)
python3 -m uvicorn backend.trace_api:app --reload --port 8000

# Production mode
python3 -m uvicorn backend.trace_api:app --host 0.0.0.0 --port 8000
```

### Testing and Debugging
```bash
# Health check
curl http://localhost:8000/

# List all traces
curl http://localhost:8000/api/traces

# Get specific trace
curl http://localhost:8000/api/traces/{trace_id}

# Get annotation stats
curl http://localhost:8000/api/annotations/stats

# View API documentation
open http://localhost:8000/docs
```

### Data Management
```bash
# Backup annotations before making changes
cp data/annotations.json data/annotations.backup.json

# View trace files
ls data/traces/

# Count traces
ls data/traces/*.json | wc -l

# Kill server if port is in use
lsof -ti:8000 | xargs kill -9
```

## Architecture

### System Flow
```
Trace Files (JSON) → TraceLogger → FastAPI → REST API → React Frontend
                                      ↓
                                Annotations (JSON)
```

### Core Components

**backend/trace_api.py** - Main FastAPI application
- Defines all REST endpoints for traces and annotations
- Handles CORS for frontend (ports 5173, 3000)
- Uses Pydantic models for validation
- Stores annotations in `data/annotations.json`

**backend/trace_logging.py** - Trace data models and logging
- Defines the complete trace schema using Pydantic
- Key models: `Trace`, `UserContext`, `SystemReasoning`, `Output`, `UserFeedback`
- `TraceLogger` class handles loading/saving traces from filesystem
- Traces stored as JSON files named: `YYYYMMDD_HHMMSS_{trace_id}.json`

**backend/config.py** - Configuration management
- Manages project paths (PROJECT_ROOT, DATA_DIR, etc.)
- Loads environment variables from .env (though OpenAI API key check may not be needed for deployment)
- Creates required data directories on import

### Data Structure

**Trace Schema (Pydantic models):**
- `UserContext`: goal, experience_level, equipment_available, time_available_minutes, injuries_constraints, user_query
- `SystemReasoning`: rag_query, retrieved_protocols, coach_prompt, coach_response, response_time_ms, model_used
- `Output`: recommendation, protocols_cited, safety_warnings
- `UserFeedback`: rating, followed_through, comments (optional)
- `Trace`: combines all above with trace_id, timestamp, version, tags

**Annotation Schema:**
- Error flags: safety_violation, equipment_violation, progression_error, philosophy_drift, clarity_issue, adherence_unrealistic, tone_mismatch, citation_error, rag_failure, edge_case_poor
- Metadata: severity (low/medium/high), action, notes
- Stored as dict keyed by trace_id in `data/annotations.json`

**Directory Structure:**
```
data/
├── traces/              # JSON trace files (20 samples included)
├── annotations.json     # User annotations
├── raw/                 # Created by config but unused in deployment
├── processed/           # Created by config but unused in deployment
└── vectorstore/         # Created by config but unused in deployment
```

### API Endpoints

**Traces:**
- `GET /api/traces` - List all traces (optional query params: limit, tags)
- `GET /api/traces/{trace_id}` - Get specific trace by ID
- `GET /api/traces/stats` - Get trace database statistics
- `GET /api/traces/export/json` - Export all traces as JSON

**Annotations:**
- `GET /api/annotations` - Get all annotations
- `GET /api/annotations/{trace_id}` - Get annotation for specific trace
- `POST /api/annotations/{trace_id}` - Save/update annotation for trace
- `POST /api/annotations/bulk` - Save multiple annotations at once
- `GET /api/annotations/stats` - Get annotation statistics (error distribution, severity counts)

## Key Implementation Details

### Trace ID Matching
Trace files are named with first 8 chars of trace_id: `20260116_101852_57cb2ea0.json`
The `load_trace()` method uses `trace_id[:8]` for efficient lookup.

### CORS Configuration
Default CORS allows origins: `http://localhost:5173`, `http://localhost:3000`
To add production URLs, edit `backend/trace_api.py` allow_origins list.

### Error Handling
All endpoints wrap logic in try/except and raise HTTPException with appropriate status codes.

### Data Persistence
- Traces are read-only (loaded from filesystem)
- Annotations are read/write (single JSON file updated via POST endpoints)
- No database - all data in flat JSON files

## Deployment Notes

This is a minimal deployment package (20 sample traces, ~164KB total size).
- Python 3.8+ required
- No frontend included - expects separate React app to connect
- Can be deployed to Render.com, Railway, or similar platforms
- For production: remove OpenAI API key requirement from config.py if not using LLM features
- Frontend should be configured to point to deployed backend URL

## Related Documentation

- `README.md` - Deployment and quick start guide
- `QUICK_START.md` - 2-minute setup reference card
- `docs/TRACE_ANNOTATION_GUIDE.md` - Full annotation system guide with error taxonomy
- `docs/TRACE_ANNOTATION_README.md` - User guide for annotation interface
- `docs/TRACE_ANNOTATION_FEATURES.md` - Feature list
