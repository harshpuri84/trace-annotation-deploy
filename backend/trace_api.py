"""API endpoints for trace annotation system.

This module provides REST API endpoints to access traces for the annotation UI.

Usage:
    uvicorn backend.trace_api:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from typing import List, Optional, Dict, Any
import json

from backend.trace_logging import TraceLogger, Trace
from backend.config import PROJECT_ROOT
from pydantic import BaseModel

app = FastAPI(title="FlowFit Trace API", version="1.0")

# Enable CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

trace_logger = TraceLogger()
annotations_file = PROJECT_ROOT / "data" / "annotations.json"


class Annotation(BaseModel):
    """Annotation model for validation."""
    trace_id: str
    open_codes: List[str] = []
    safety_violation: bool = False
    equipment_violation: bool = False
    progression_error: bool = False
    philosophy_drift: bool = False
    clarity_issue: bool = False
    adherence_unrealistic: bool = False
    tone_mismatch: bool = False
    citation_error: bool = False
    rag_failure: bool = False
    edge_case_poor: bool = False
    severity: str = ""
    action: str = ""
    notes: str = ""


def load_annotations() -> Dict[str, Any]:
    """Load annotations from file."""
    if annotations_file.exists():
        with open(annotations_file, 'r') as f:
            return json.load(f)
    return {}


def save_annotations(annotations: Dict[str, Any]):
    """Save annotations to file."""
    annotations_file.parent.mkdir(parents=True, exist_ok=True)
    with open(annotations_file, 'w') as f:
        json.dump(annotations, f, indent=2)


@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "ok", "service": "FlowFit Trace API"}


@app.get("/api/traces")
def list_traces(limit: Optional[int] = None, tags: Optional[str] = None):
    """List all traces with optional filters.
    
    Args:
        limit: Maximum number of traces to return
        tags: Comma-separated list of tags to filter by
        
    Returns:
        List of traces
    """
    try:
        tag_list = tags.split(",") if tags else None
        traces = trace_logger.list_traces(limit=limit, tags=tag_list)
        
        return {
            "traces": [trace.model_dump() for trace in traces],
            "count": len(traces)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/traces/{trace_id}")
def get_trace(trace_id: str):
    """Get a specific trace by ID.
    
    Args:
        trace_id: Trace ID to retrieve
        
    Returns:
        Trace object
    """
    try:
        trace = trace_logger.load_trace(trace_id)
        if not trace:
            raise HTTPException(status_code=404, detail="Trace not found")
        
        return trace.model_dump()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/traces/stats")
def get_stats():
    """Get statistics about the trace database.
    
    Returns:
        Statistics dictionary
    """
    try:
        stats = trace_logger.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/traces/export/json")
def export_traces_json():
    """Export all traces as JSON array.
    
    Returns:
        Array of all traces
    """
    try:
        traces = trace_logger.list_traces()
        return {
            "traces": [trace.model_dump() for trace in traces],
            "count": len(traces),
            "export_date": "2026-01-16"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/annotations")
def get_all_annotations():
    """Get all annotations.
    
    Returns:
        Dictionary of all annotations keyed by trace_id
    """
    try:
        return load_annotations()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/annotations/{trace_id}")
def get_annotation(trace_id: str):
    """Get annotation for a specific trace.
    
    Args:
        trace_id: Trace ID
        
    Returns:
        Annotation object or None
    """
    try:
        annotations = load_annotations()
        return annotations.get(trace_id, None)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/annotations/{trace_id}")
def save_annotation(trace_id: str, annotation: Annotation):
    """Save or update annotation for a trace.
    
    Args:
        trace_id: Trace ID
        annotation: Annotation data
        
    Returns:
        Success message
    """
    try:
        annotations = load_annotations()
        annotations[trace_id] = annotation.model_dump()
        save_annotations(annotations)
        return {"success": True, "trace_id": trace_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/annotations/bulk")
def save_bulk_annotations(annotations_data: Dict[str, Any] = Body(...)):
    """Save multiple annotations at once.
    
    Args:
        annotations_data: Dictionary of annotations keyed by trace_id
        
    Returns:
        Success message with count
    """
    try:
        existing = load_annotations()
        existing.update(annotations_data)
        save_annotations(existing)
        return {"success": True, "count": len(annotations_data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/annotations/stats")
def get_annotation_stats():
    """Get statistics about annotations.
    
    Returns:
        Statistics about annotations
    """
    try:
        annotations = load_annotations()
        
        if not annotations:
            return {
                "total_annotated": 0,
                "with_errors": 0,
                "error_distribution": {},
                "severity_distribution": {}
            }
        
        error_keys = [
            'safety_violation', 'equipment_violation', 'progression_error',
            'philosophy_drift', 'clarity_issue', 'adherence_unrealistic',
            'tone_mismatch', 'citation_error', 'rag_failure', 'edge_case_poor'
        ]
        
        error_counts = {key: 0 for key in error_keys}
        severity_counts = {"low": 0, "medium": 0, "high": 0, "": 0}
        with_errors = 0
        
        for annotation in annotations.values():
            has_error = False
            for key in error_keys:
                if annotation.get(key, False):
                    error_counts[key] += 1
                    has_error = True
            
            if has_error:
                with_errors += 1
            
            severity = annotation.get('severity', '')
            if severity in severity_counts:
                severity_counts[severity] += 1
        
        return {
            "total_annotated": len(annotations),
            "with_errors": with_errors,
            "error_distribution": error_counts,
            "severity_distribution": severity_counts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
