# Trace Annotation System - Quick Start Card

## 🚀 Get Running in 2 Minutes

```bash
./install.sh    # Install dependencies
./start.sh      # Start server
```

**Backend:** http://localhost:8000  
**API Docs:** http://localhost:8000/docs

---

## 📋 API Endpoints

```bash
GET  /                          # Health check
GET  /api/traces                # List all traces (20 samples)
GET  /api/traces/{id}           # Get specific trace
GET  /api/annotations           # Get all annotations
GET  /api/annotations/{id}      # Get specific annotation
POST /api/annotations/{id}      # Save annotation
GET  /api/annotations/stats     # Get statistics
```

---

## 🧪 Quick Test

```bash
# Health check
curl http://localhost:8000/

# List traces
curl http://localhost:8000/api/traces

# Get stats
curl http://localhost:8000/api/annotations/stats
```

---

## 🌐 Deploy Online (Free)

### Option 1: Render.com (Backend)
1. Push to GitHub
2. Create Web Service on Render.com
3. Build: `pip install -r requirements.txt`
4. Start: `uvicorn backend.trace_api:app --host 0.0.0.0 --port $PORT`

### Option 2: Vercel (Frontend)
```bash
vercel deploy
```

---

## 📦 What's Inside

- **20 sample traces** (reduced dataset)
- **FastAPI backend** with REST API
- **Complete documentation** (3 guides)
- **Ready-to-run** scripts

---

## 🔧 Common Tasks

### Change Port
Edit `start.sh`:
```bash
python3 -m uvicorn backend.trace_api:app --port 8080
```

### Add More Traces
```bash
cp /path/to/traces/*.json data/traces/
```

### Backup Annotations
```bash
cp data/annotations.json data/annotations.backup.json
```

---

## 🆘 Troubleshooting

**Port in use:**
```bash
lsof -ti:8000 | xargs kill -9
```

**Module error:**
```bash
pip3 install -r requirements.txt
```

**CORS error:**
Edit `backend/trace_api.py` → add your URL to `allow_origins`

---

## 📚 Documentation

- `README.md` - Full deployment guide
- `docs/TRACE_ANNOTATION_README.md` - User guide
- `docs/TRACE_ANNOTATION_GUIDE.md` - Complete reference
- `docs/TRACE_ANNOTATION_FEATURES.md` - Feature list

---

## ✅ Success Checklist

- [ ] `./install.sh` runs without errors
- [ ] `./start.sh` starts server
- [ ] http://localhost:8000 shows `{"status":"ok"}`
- [ ] http://localhost:8000/docs shows API documentation
- [ ] `/api/traces` returns 20 traces
- [ ] `/api/annotations` returns `{}`

---

**Need help?** Check `README.md` for detailed instructions.

**Package size:** 25KB  
**Traces:** 20 samples  
**Requirements:** Python 3.8+
