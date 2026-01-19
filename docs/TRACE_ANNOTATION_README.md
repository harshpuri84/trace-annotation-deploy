# Trace Annotation System - Quick Start

## What is this?

A web-based UI for systematically reviewing and annotating FlowFit coach responses to identify quality issues and prioritize improvements.

## Quick Start (3 steps)

### 1. Generate Traces
```bash
python3 generate_traces.py --limit 10
```

### 2. Start System
```bash
./run_trace_annotation.sh
```

### 3. Annotate
Browser opens automatically to: http://localhost:5173/trace

## What You'll See

### Three View Modes

**📋 List View** (Default)
- See all traces at once with status indicators
- Filter by: All, Unannotated, Annotated, With Errors
- Search by query text or goal
- Visual status badges (✓ complete, ✗ error, ○ unannotated)
- Click any trace to annotate

**📊 Dashboard View**
- Summary cards (total, annotated, errors, remaining)
- Error distribution bar chart
- Severity distribution breakdown
- Real-time statistics

**🔍 Detail View** (Annotation Mode)
- **Left Side**: Trace details (query, context, protocols, response)
- **Right Side**: Annotation interface
  - 10 error taxonomy flags
  - Severity selector (Low/Medium/High)
  - Action field (what needs fixing)
  - Notes field (observations)

## Export Results

Click "Export CSV" → Get `trace_annotations_YYYY-MM-DD.csv`

## Example Workflow

```
1. Read user query: "I have chronic back pain. What exercises?"
2. Check context: 10 min, no equipment, no constraints
3. Read response: Suggests 10 min mobility flow
4. Flag issues:
   ✓ Safety Violation (missing medical disclaimer)
   ✗ Equipment Violation (no equipment required ✓)
   ✗ Other errors
5. Severity: Medium
6. Action: "Add medical disclaimer prompt for injury queries"
7. Notes: "Good protocol suggestion but needs safety warning"
8. → Next trace
```

## Persistence

**✅ Annotations are persistent!**
- Saved to backend at `data/annotations.json`
- Survives browser restart and system reboot
- Auto-saves on every change
- Real-time sync with statistics

## Navigation

- **List View**: Click any trace to open detail view
- **Detail View**: Use ◀ ▶ buttons or "Back to List"
- **View Switcher**: Toggle between List 📋 and Dashboard 📊 in header
- **Filters**: Quickly find unannotated or error traces
- **Search**: Find specific queries by keyword

## Analysis

After annotating all traces:

```python
import pandas as pd

df = pd.read_csv('trace_annotations_2026-01-16.csv')

# Top errors
error_cols = ['safety_violation', 'equipment_violation', ...]
print(df[error_cols].sum().sort_values(ascending=False))

# Error rate by goal
print(df.groupby('goal')[error_cols].mean())
```

## Troubleshooting

**No traces showing?**
```bash
ls data/traces/  # Check traces exist
python3 generate_traces.py --limit 5  # Generate some
```

**Backend not running?**
```bash
python3 -m uvicorn backend.trace_api:app --reload --port 8000
```

**Frontend not running?**
```bash
cd flowfit-frontend && npm run dev
```

## File Structure

```
flowfit/
├── backend/trace_api.py              # Backend API
├── flowfit-frontend/src/pages/
│   └── TraceViewer.tsx               # Annotation UI
├── data/traces/                      # Generated traces
├── generate_traces.py                # Trace generator
├── run_trace_annotation.sh           # Startup script
└── TRACE_ANNOTATION_GUIDE.md         # Full documentation
```

## Next Steps

1. Annotate 10-20 traces
2. Export CSV
3. Analyze error distribution
4. Identify top 3-5 priority fixes
5. Create improvement plan

---

**Full documentation:** See `TRACE_ANNOTATION_GUIDE.md`

**Error taxonomy details:** See error definitions in guide

**Support:** Check logs in `/tmp/flowfit-trace-*.log`
