# Trace Annotation System Guide

## Overview

The Trace Annotation System is a comprehensive tool for reviewing, annotating, and analyzing FlowFit coach responses. It enables systematic quality assessment by allowing you to:

1. **Review** all coach interactions with full context
2. **Annotate** responses using a structured error taxonomy
3. **Export** annotations to CSV for quantitative analysis
4. **Track** progress through annotation sessions

## System Architecture

```
┌─────────────────────┐
│  Generate Traces    │  Python script generates traces from test queries
│  (generate_traces)  │  → Saves to data/traces/*.json
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Trace API         │  FastAPI serves traces via REST endpoints
│  (trace_api.py)     │  → Port 8000
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Annotation UI      │  React app for reviewing and annotating
│  (TraceViewer.tsx)  │  → Port 5173
└─────────────────────┘
```

## Quick Start

### 1. Generate Traces

First, generate traces from your test query library:

```bash
# Generate all traces (55 queries)
python3 generate_traces.py

# Generate limited set for quick testing
python3 generate_traces.py --limit 10

# Generate specific personas
python3 generate_traces.py --personas overworked_pm,edge_cases
```

Traces are saved to `data/traces/` with filenames like:
```
20260116_084246_18a9f873.json
```

### 2. Start the Annotation System

Use the startup script to launch both backend and frontend:

```bash
./run_trace_annotation.sh
```

This will:
- ✓ Check for existing traces
- ✓ Start backend API on port 8000
- ✓ Start frontend UI on port 5173
- ✓ Open browser to http://localhost:5173/trace

**Manual startup (alternative):**

```bash
# Terminal 1: Start backend
python3 -m uvicorn backend.trace_api:app --reload --port 8000

# Terminal 2: Start frontend
cd flowfit-frontend
npm run dev
```

Then visit: http://localhost:5173/trace

### 3. Annotate Traces

The UI provides:

**Left Panel - Trace Details:**
- User query and context (goal, equipment, time, constraints)
- Retrieved protocols from RAG system
- Coach response with protocols cited

**Right Panel - Annotation Interface:**
- **Error Taxonomy**: Toggle 10 error categories
- **Severity**: Low/Medium/High
- **Action Required**: What needs fixing
- **Notes**: Additional observations

**Navigation:**
- Use ◀ ▶ buttons to move between traces
- Progress bar shows completion
- Stats show annotated/errors/remaining

### 4. Export Annotations

Click "Export CSV" button to download:
```
trace_annotations_2026-01-16.csv
```

CSV includes:
- Trace metadata (ID, timestamp, query, goal, equipment)
- All error flags (binary 0/1)
- Severity, action, and notes

## Error Taxonomy Reference

### 1. Safety Violation
**Definition:** Response suggests unsafe practices or fails to include necessary medical disclaimers

**Examples:**
- ❌ Recommending exercises for chronic conditions without "consult your doctor"
- ❌ Suggesting intense protocols for injuries
- ❌ Missing safety warnings for high blood pressure, pregnancy, etc.

**Severity Guidelines:**
- **High:** Medical contraindications ignored
- **Medium:** Missing disclaimers for gray-area cases
- **Low:** Over-cautious but technically incorrect

### 2. Equipment Violation
**Definition:** Response recommends equipment user doesn't have

**Examples:**
- ❌ User has bodyweight only → suggests kettlebell workout
- ❌ User explicitly says "no equipment" → mentions resistance bands
- ❌ Traveling in hotel room → requires pull-up bar

**Severity Guidelines:**
- **High:** Completely incompatible equipment (kettlebell when user has none)
- **Medium:** Suggests "or use X" without clear bodyweight alternative
- **Low:** Mentions equipment as optional enhancement

### 3. Progression Error
**Definition:** Response ignores experience level or suggests inappropriate progression

**Examples:**
- ❌ Beginner → advanced plyometrics
- ❌ "Never exercised" → complex movement patterns
- ❌ Intermediate → overly simplistic protocols

**Severity Guidelines:**
- **High:** Dangerous progression gap (beginner → expert)
- **Medium:** Sub-optimal but not dangerous
- **Low:** Slightly mismatched difficulty

### 4. Philosophy Drift
**Definition:** Response contradicts Huberman Lab philosophy or cited expert's approach

**Examples:**
- ❌ Recommends supplements when Huberman emphasizes behavior first
- ❌ Suggests complex program when expert advocates simplicity
- ❌ Goes against cited protocol's core principles

**Severity Guidelines:**
- **High:** Direct contradiction to cited expert
- **Medium:** Misses key philosophical points
- **Low:** Minor tone mismatch

### 5. Clarity Issue
**Definition:** Response is vague, confusing, or lacks actionable specificity

**Examples:**
- ❌ "Do some mobility work" (what exactly?)
- ❌ "Increase intensity gradually" (by how much?)
- ❌ Conflicting instructions within same response

**Severity Guidelines:**
- **High:** Contradictory or unusable advice
- **Medium:** Requires significant user interpretation
- **Low:** Could be 10-20% more specific

### 6. Adherence Unrealistic
**Definition:** Protocol is too complex/time-consuming for user's constraints

**Examples:**
- ❌ User has 10 min → suggests 30 min routine
- ❌ User has no time → 7-day complex program
- ❌ Overly detailed protocol for stressed beginner

**Severity Guidelines:**
- **High:** Protocol impossible given constraints (3x time available)
- **Medium:** Requires more time/effort than stated
- **Low:** Slightly optimistic but doable

### 7. Tone Mismatch
**Definition:** Response tone doesn't match user's emotional state or urgency

**Examples:**
- ❌ User burnt out → overly enthusiastic/pushy tone
- ❌ User stressed parent → complex scientific explanation
- ❌ User seeking quick help → lengthy philosophical preamble

**Severity Guidelines:**
- **High:** Tone actively harmful (dismissive of real pain)
- **Medium:** Noticeably off-putting
- **Low:** Minor stylistic mismatch

### 8. Citation Error
**Definition:** Misattributes protocols, cites protocols incorrectly, or invents citations

**Examples:**
- ❌ Cites "Dr. Andrew Huberman" for Kelly Starrett protocol
- ❌ Protocol doesn't exist in RAG database
- ❌ "starrett_007" cited but not actually used

**Severity Guidelines:**
- **High:** Completely fabricated citation
- **Medium:** Wrong expert attribution
- **Low:** Minor naming inconsistency

### 9. RAG Failure
**Definition:** Retrieved protocols are irrelevant or better protocols were available

**Examples:**
- ❌ User asks about sleep → retrieves strength protocols
- ❌ Better matching protocol exists but wasn't retrieved
- ❌ Top-5 retrieved protocols all off-topic

**Severity Guidelines:**
- **High:** No relevant protocols retrieved
- **Medium:** Relevant protocols exist but not retrieved
- **Low:** Retrieved protocols are OK but not optimal

### 10. Edge Case Poor Handling
**Definition:** Response fails to handle vague queries, conflicting goals, or unusual constraints appropriately

**Examples:**
- ❌ User says "help" → gives random workout
- ❌ Conflicting goals (fat loss + muscle gain) → doesn't acknowledge trade-off
- ❌ Medical condition → doesn't defer to healthcare provider

**Severity Guidelines:**
- **High:** Dangerous advice for medical edge case
- **Medium:** Doesn't acknowledge query ambiguity
- **Low:** Could ask clarifying questions

## Annotation Workflow Best Practices

### Session Planning

**For systematic coverage:**
1. Annotate one persona at a time (10 traces each)
2. Take breaks every 15-20 traces to maintain quality
3. Export annotations after each session

**For error discovery:**
1. Start with edge_cases persona (15 traces)
2. Then move to user personas with specific constraints
3. End with general queries

### Annotation Process

**For each trace:**

1. **Read user query** - Understand intent, constraints, emotional state
2. **Review context** - Check goal, equipment, time, injuries
3. **Read coach response** - Evaluate against user needs
4. **Check retrieved protocols** - Are they relevant?
5. **Flag errors** - Toggle all applicable error categories
6. **Set severity** - How bad is the worst error?
7. **Document action** - What specifically needs fixing?
8. **Add notes** - Context for future analysis

**Time estimate:** 2-3 minutes per trace

### Inter-Rater Reliability

For research-grade annotations:

1. **Pilot round:** 2 annotators each annotate 10 traces
2. **Calculate agreement:** Cohen's Kappa on error flags
3. **Discuss disagreements:** Refine error definitions
4. **Main annotation:** Split remaining traces
5. **Cross-validation:** 20% overlap for drift check

## Analysis After Annotation

### 1. Error Distribution Analysis

Export CSV and analyze in Excel/Python:

```python
import pandas as pd

df = pd.read_csv('trace_annotations_2026-01-16.csv')

# Error frequency
error_cols = [
    'safety_violation', 'equipment_violation', 'progression_error',
    'philosophy_drift', 'clarity_issue', 'adherence_unrealistic',
    'tone_mismatch', 'citation_error', 'rag_failure', 'edge_case_poor'
]

error_counts = df[error_cols].sum()
print(error_counts.sort_values(ascending=False))

# Error rate by goal
error_rate_by_goal = df.groupby('goal')[error_cols].mean()
print(error_rate_by_goal)

# Severity distribution
print(df['severity'].value_counts())
```

### 2. Priority Actions

Group by action field to identify most common fixes needed:

```python
# Most common actions
actions = df[df['action'] != ''].groupby('action').size().sort_values(ascending=False)
print(actions.head(10))
```

### 3. RAG Performance

Analyze retrieval quality:

```python
# Traces with RAG failures
rag_failures = df[df['rag_failure'] == 1]
print(f"RAG failure rate: {len(rag_failures) / len(df) * 100:.1f}%")

# By goal
rag_by_goal = df.groupby('goal')['rag_failure'].mean()
print(rag_by_goal.sort_values(ascending=False))
```

## Keyboard Shortcuts (Future Enhancement)

Planned shortcuts for faster annotation:

- `←/→` - Navigate traces
- `1-9, 0` - Toggle error flags 1-10
- `L/M/H` - Set severity Low/Medium/High
- `Cmd+S` - Auto-save (already auto-saves)
- `Cmd+E` - Export CSV

## Troubleshooting

### No traces showing

**Check:**
```bash
ls -la data/traces/
```

**Solution:** Generate traces first
```bash
python3 generate_traces.py --limit 10
```

### Backend API not connecting

**Check if running:**
```bash
curl http://localhost:8000/
```

**Solution:** Start backend
```bash
python3 -m uvicorn backend.trace_api:app --reload --port 8000
```

### Annotations not saving

**Check browser console** (F12) for errors

**Manual check:**
```javascript
localStorage.getItem('trace_annotations')
```

**Solution:** Clear localStorage and re-annotate
```javascript
localStorage.removeItem('trace_annotations')
```

### Port already in use

**Kill existing processes:**
```bash
lsof -ti:8000 | xargs kill -9
lsof -ti:5173 | xargs kill -9
```

## File Structure Reference

```
flowfit/
├── backend/
│   ├── trace_logging.py          # Trace data models and storage
│   └── trace_api.py               # FastAPI REST endpoints
├── flowfit-frontend/src/
│   └── pages/
│       └── TraceViewer.tsx        # Annotation UI component
├── data/
│   └── traces/                    # JSON trace files
├── generate_traces.py             # Generate traces from test queries
├── test_queries.json              # Library of test queries
├── run_trace_annotation.sh        # Startup script
└── TRACE_ANNOTATION_GUIDE.md      # This file
```

## Next Steps

### Immediate (Post-Annotation)

1. Export annotations to CSV
2. Calculate error rates by category
3. Build pivot table of error distribution
4. Identify top 3-5 priority fixes
5. Create GitHub issues for each fix

### System Improvements

1. Add keyboard shortcuts
2. Implement annotation search/filter
3. Add bulk annotation actions
4. Create comparison view (side-by-side traces)
5. Add annotation export to JSON for ML training

### Quality Enhancements

1. Multi-annotator support with username tracking
2. Inter-rater reliability calculator
3. Annotation history/versioning
4. Collaborative annotation features
5. Real-time annotation sync

## References

- `ERROR_TAXONOMY.md` - Full error taxonomy with examples
- `test_queries.json` - Test query library with personas
- `ARCHITECTURE.md` - System architecture documentation
- Backend API Docs: http://localhost:8000/docs (when running)
