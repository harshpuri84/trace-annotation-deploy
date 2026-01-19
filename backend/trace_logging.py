"""Trace logging system for FlowFit coach agent.

This module provides structured logging of all coach interactions for
error analysis and systematic quality improvement.

Usage:
    from backend.trace_logging import TraceLogger, Trace
    
    logger = TraceLogger()
    trace = logger.create_trace(user_context, system_reasoning, output)
    logger.save_trace(trace)
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

from backend.config import PROJECT_ROOT


class UserContext(BaseModel):
    """User context for a coach interaction."""
    goal: str = Field(..., description="User's wellness goal (sleep, strength, etc.)")
    experience_level: Optional[str] = Field(None, description="beginner, intermediate, advanced")
    equipment_available: List[str] = Field(default_factory=list, description="Available equipment")
    time_available_minutes: Optional[int] = Field(None, description="Time available for protocol")
    injuries_constraints: List[str] = Field(default_factory=list, description="Injuries or limitations")
    user_query: str = Field(..., description="User's original query")


class RetrievedProtocol(BaseModel):
    """Information about a retrieved protocol."""
    id: str
    title: str
    expert: str
    similarity_score: Optional[float] = None


class SystemReasoning(BaseModel):
    """System's reasoning and internal state."""
    rag_query: str = Field(..., description="Query sent to RAG system")
    retrieved_protocols: List[RetrievedProtocol] = Field(default_factory=list)
    coach_prompt: Optional[str] = Field(None, description="Full prompt sent to LLM")
    coach_response: str = Field(..., description="Raw response from LLM")
    response_time_ms: int = Field(..., description="Time to generate response")
    model_used: str = Field(default="gpt-4o", description="LLM model used")


class Output(BaseModel):
    """Coach's output to user."""
    recommendation: str = Field(..., description="Final recommendation shown to user")
    protocols_cited: List[str] = Field(default_factory=list, description="Protocol IDs cited")
    safety_warnings: List[str] = Field(default_factory=list, description="Safety disclaimers")


class UserFeedback(BaseModel):
    """User feedback on the recommendation (optional)."""
    rating: Optional[int] = Field(None, ge=1, le=5, description="User rating 1-5")
    followed_through: Optional[bool] = Field(None, description="Did user follow the protocol")
    comments: Optional[str] = Field(None, description="User's feedback comments")


class Trace(BaseModel):
    """Complete trace of a coach interaction."""
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    user_context: UserContext
    system_reasoning: SystemReasoning
    output: Output
    user_feedback: Optional[UserFeedback] = None
    
    # Metadata
    version: str = Field(default="1.0", description="Trace schema version")
    tags: List[str] = Field(default_factory=list, description="Tags for filtering/search")


class TraceLogger:
    """Logger for coach agent traces."""
    
    def __init__(self, traces_dir: Optional[Path] = None):
        """Initialize trace logger.
        
        Args:
            traces_dir: Directory to save traces. Defaults to PROJECT_ROOT/data/traces
        """
        if traces_dir is None:
            traces_dir = PROJECT_ROOT / "data" / "traces"
        
        self.traces_dir = Path(traces_dir)
        self.traces_dir.mkdir(parents=True, exist_ok=True)
    
    def create_trace(
        self,
        user_context: UserContext,
        system_reasoning: SystemReasoning,
        output: Output,
        user_feedback: Optional[UserFeedback] = None,
        tags: Optional[List[str]] = None
    ) -> Trace:
        """Create a new trace.
        
        Args:
            user_context: User's context and query
            system_reasoning: System's internal reasoning
            output: Coach's output
            user_feedback: Optional user feedback
            tags: Optional tags for filtering
            
        Returns:
            Trace object
        """
        return Trace(
            user_context=user_context,
            system_reasoning=system_reasoning,
            output=output,
            user_feedback=user_feedback,
            tags=tags or []
        )
    
    def save_trace(self, trace: Trace) -> Path:
        """Save trace to JSON file.
        
        Args:
            trace: Trace to save
            
        Returns:
            Path to saved file
        """
        # Generate filename: YYYYMMDD_HHMMSS_trace_id.json
        timestamp = datetime.fromisoformat(trace.timestamp)
        filename = f"{timestamp.strftime('%Y%m%d_%H%M%S')}_{trace.trace_id[:8]}.json"
        filepath = self.traces_dir / filename
        
        # Save as formatted JSON
        with open(filepath, 'w') as f:
            json.dump(trace.model_dump(), f, indent=2)
        
        return filepath
    
    def load_trace(self, trace_id: str) -> Optional[Trace]:
        """Load trace by ID.
        
        Args:
            trace_id: Trace ID to load
            
        Returns:
            Trace object or None if not found
        """
        # Find file containing this trace_id
        for filepath in self.traces_dir.glob("*.json"):
            if trace_id[:8] in filepath.name:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                return Trace(**data)
        
        return None
    
    def list_traces(
        self,
        limit: Optional[int] = None,
        tags: Optional[List[str]] = None,
        since: Optional[datetime] = None
    ) -> List[Trace]:
        """List traces with optional filters.
        
        Args:
            limit: Maximum number of traces to return
            tags: Filter by tags (any match)
            since: Filter by timestamp (after this time)
            
        Returns:
            List of Trace objects
        """
        traces = []
        
        # Load all trace files
        for filepath in sorted(self.traces_dir.glob("*.json"), reverse=True):
            try:
                with open(filepath, 'r') as f:
                    data = json.load(f)
                trace = Trace(**data)
                
                # Apply filters
                if since and datetime.fromisoformat(trace.timestamp) < since:
                    continue
                
                if tags and not any(tag in trace.tags for tag in tags):
                    continue
                
                traces.append(trace)
                
                # Check limit
                if limit and len(traces) >= limit:
                    break
                    
            except Exception as e:
                print(f"Warning: Failed to load {filepath}: {e}")
                continue
        
        return traces
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about collected traces.
        
        Returns:
            Dictionary with trace statistics
        """
        traces = self.list_traces()
        
        if not traces:
            return {
                "total_traces": 0,
                "date_range": None,
                "goals": {},
                "tags": {},
                "avg_response_time_ms": 0
            }
        
        # Calculate stats
        goals = {}
        tags_count = {}
        response_times = []
        
        for trace in traces:
            # Count goals
            goal = trace.user_context.goal
            goals[goal] = goals.get(goal, 0) + 1
            
            # Count tags
            for tag in trace.tags:
                tags_count[tag] = tags_count.get(tag, 0) + 1
            
            # Response times
            response_times.append(trace.system_reasoning.response_time_ms)
        
        return {
            "total_traces": len(traces),
            "date_range": {
                "earliest": traces[-1].timestamp,
                "latest": traces[0].timestamp
            },
            "goals": goals,
            "tags": tags_count,
            "avg_response_time_ms": sum(response_times) / len(response_times) if response_times else 0
        }


# CLI for trace management
if __name__ == "__main__":
    import sys
    
    logger = TraceLogger()
    
    if len(sys.argv) < 2:
        print("Usage: python -m backend.trace_logging <command>")
        print("Commands:")
        print("  stats    - Show trace statistics")
        print("  list     - List all traces")
        print("  show <id> - Show specific trace")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "stats":
        stats = logger.get_stats()
        print(f"\n{'='*60}")
        print("TRACE STATISTICS")
        print(f"{'='*60}")
        print(f"Total traces: {stats['total_traces']}")
        if stats['date_range']:
            print(f"Date range: {stats['date_range']['earliest']} to {stats['date_range']['latest']}")
        print(f"Avg response time: {stats['avg_response_time_ms']:.0f}ms")
        print(f"\nGoals distribution:")
        for goal, count in stats['goals'].items():
            print(f"  {goal}: {count}")
        if stats['tags']:
            print(f"\nTags:")
            for tag, count in stats['tags'].items():
                print(f"  {tag}: {count}")
    
    elif command == "list":
        traces = logger.list_traces(limit=20)
        print(f"\n{'='*60}")
        print(f"RECENT TRACES (showing {len(traces)})")
        print(f"{'='*60}")
        for trace in traces:
            print(f"\nID: {trace.trace_id[:8]}... | {trace.timestamp}")
            print(f"Query: {trace.user_context.user_query[:60]}...")
            print(f"Goal: {trace.user_context.goal} | Response time: {trace.system_reasoning.response_time_ms}ms")
    
    elif command == "show" and len(sys.argv) > 2:
        trace_id = sys.argv[2]
        trace = logger.load_trace(trace_id)
        if trace:
            print(json.dumps(trace.model_dump(), indent=2))
        else:
            print(f"Trace {trace_id} not found")
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
