# Deployment Guide: Trace Annotation System

Complete guide to deploy the backend on Render.com and frontend on Vercel.

## Prerequisites

- GitHub account (for both Render and Vercel)
- Git repository with your code pushed to GitHub
- React frontend codebase (separate from this backend)

## Part 1: Deploy Backend to Render.com

### Step 1: Push Code to GitHub

```bash
# If you haven't set up a remote yet
git remote add origin https://github.com/YOUR_USERNAME/trace-annotation-deploy.git

# Commit and push
git add .
git commit -m "Prepare for Render.com deployment"
git push -u origin main
```

### Step 2: Create Render.com Account

1. Go to https://render.com
2. Sign up using your GitHub account
3. Authorize Render to access your repositories

### Step 3: Create New Web Service

1. Click **"New +"** button in Render dashboard
2. Select **"Web Service"**
3. Connect your GitHub repository:
   - Choose **"trace-annotation-deploy"** (or your repo name)
   - Click **"Connect"**

### Step 4: Configure Web Service

Fill in the following settings:

**Basic Settings:**
- **Name:** `trace-annotation-api` (or any name you prefer)
- **Region:** Choose closest to your users (e.g., Oregon USA)
- **Branch:** `main`
- **Runtime:** `Python 3`

**Build & Deploy:**
- **Build Command:** 
  ```
  pip install -r requirements.txt
  ```
- **Start Command:**
  ```
  uvicorn backend.trace_api:app --host 0.0.0.0 --port $PORT
  ```

**Instance Type:**
- Select **"Free"** (for testing) or **"Starter"** (for production)

### Step 5: Environment Variables (Optional)

If you need OpenAI API key for generating traces:
1. Scroll to **"Environment Variables"**
2. Add: `OPENAI_API_KEY` = `your_key_here`

*Note: Not required for serving existing traces*

### Step 6: Deploy

1. Click **"Create Web Service"**
2. Render will automatically:
   - Clone your repository
   - Install dependencies
   - Start your FastAPI server
3. Wait 2-3 minutes for deployment to complete

### Step 7: Get Your Backend URL

Once deployed, you'll see:
```
Your service is live at https://trace-annotation-api.onrender.com
```

**Copy this URL** - you'll need it for frontend configuration.

### Step 8: Test Backend

```bash
# Health check
curl https://trace-annotation-api.onrender.com/

# List traces
curl https://trace-annotation-api.onrender.com/api/traces

# View API docs
open https://trace-annotation-api.onrender.com/docs
```

### Step 9: Update CORS Settings

Before deploying frontend, update CORS in your backend:

1. Go to your local `backend/trace_api.py`
2. Update the `allow_origins` list:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://your-frontend.vercel.app",  # Add your Vercel URL here (update after frontend deploy)
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

3. Commit and push:
```bash
git add backend/trace_api.py
git commit -m "Update CORS for production frontend"
git push
```

Render will automatically redeploy with the new CORS settings.

---

## Part 2: Deploy Frontend to Vercel

### Prerequisites for Frontend

Your React frontend should have:
- A `package.json` with build scripts
- Environment variable for API URL
- CORS-compatible API calls

### Step 1: Prepare Frontend for Deployment

**1. Create environment variable configuration:**

Create `.env.production` in your frontend:
```bash
VITE_API_URL=https://trace-annotation-api.onrender.com
```

**2. Update API calls to use environment variable:**

In your frontend code (e.g., `src/services/api.ts`):
```typescript
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const fetchTraces = async () => {
  const response = await fetch(`${API_BASE_URL}/api/traces`);
  return response.json();
};
```

**3. Ensure build script exists:**

Check `package.json`:
```json
{
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  }
}
```

### Step 2: Push Frontend to GitHub

```bash
# In your frontend directory
git add .
git commit -m "Configure for Vercel deployment"
git push
```

### Step 3: Deploy to Vercel

**Option A: Using Vercel Dashboard**

1. Go to https://vercel.com
2. Sign up/login with GitHub
3. Click **"Add New Project"**
4. Import your frontend repository
5. Configure project:
   - **Framework Preset:** Vite (auto-detected)
   - **Build Command:** `npm run build` (auto-filled)
   - **Output Directory:** `dist` (auto-filled)
6. Add Environment Variable:
   - Key: `VITE_API_URL`
   - Value: `https://trace-annotation-api.onrender.com`
7. Click **"Deploy"**

**Option B: Using Vercel CLI**

```bash
# Install Vercel CLI
npm i -g vercel

# In your frontend directory
vercel login
vercel

# Follow prompts:
# - Link to existing project? No
# - Project name? trace-annotation-frontend
# - Directory? ./
# - Want to override settings? No

# Set environment variable
vercel env add VITE_API_URL production
# Enter: https://trace-annotation-api.onrender.com

# Deploy to production
vercel --prod
```

### Step 4: Get Your Frontend URL

Vercel will provide:
```
https://trace-annotation-frontend.vercel.app
```

### Step 5: Update Backend CORS (Final Step)

Now that you have your Vercel URL:

1. Edit `backend/trace_api.py` locally
2. Add your Vercel URL to `allow_origins`:
```python
allow_origins=[
    "http://localhost:5173",
    "http://localhost:3000",
    "https://trace-annotation-frontend.vercel.app",  # Your actual Vercel URL
],
```
3. Commit and push:
```bash
git add backend/trace_api.py
git commit -m "Add production frontend URL to CORS"
git push
```

Render will auto-deploy the update in ~2 minutes.

---

## Testing Your Deployment

### Test Backend
```bash
curl https://trace-annotation-api.onrender.com/api/traces
```

### Test Frontend
1. Open `https://trace-annotation-frontend.vercel.app`
2. Verify traces load from backend
3. Test annotation save functionality
4. Check browser console for CORS errors

---

## Troubleshooting

### Backend Issues

**Problem: 502 Bad Gateway**
- Solution: Check Render logs for Python errors
- Verify `requirements.txt` has all dependencies
- Ensure start command uses `$PORT` variable

**Problem: Build fails**
- Solution: Check Python version compatibility
- Verify `requirements.txt` syntax
- Check Render build logs for specific errors

**Problem: Traces don't load**
- Solution: Ensure `data/traces/` directory exists in repo
- Verify trace JSON files are committed
- Check file paths in `backend/trace_logging.py`

### Frontend Issues

**Problem: CORS errors**
- Solution: Verify backend CORS includes your Vercel URL
- Check exact URL matches (no trailing slashes)
- Wait 2 minutes for Render auto-deploy after CORS update

**Problem: API calls fail**
- Solution: Check `VITE_API_URL` environment variable in Vercel
- Verify backend is running (test with curl)
- Check browser Network tab for actual errors

**Problem: Build fails on Vercel**
- Solution: Ensure `package.json` has all dependencies
- Check Node version compatibility
- Verify build command and output directory

### Free Tier Limitations

**Render.com Free Tier:**
- Service spins down after 15 minutes of inactivity
- First request after spin-down takes ~30 seconds
- 750 hours/month free (enough for testing)

**Solution for cold starts:**
- Upgrade to paid tier ($7/month)
- Or use a uptime monitoring service to ping every 10 minutes

---

## Custom Domains (Optional)

### For Backend (Render)
1. Go to your service in Render dashboard
2. Click **"Settings"** → **"Custom Domain"**
3. Add your domain (e.g., `api.yourdomain.com`)
4. Update DNS records as instructed

### For Frontend (Vercel)
1. Go to project settings in Vercel
2. Click **"Domains"**
3. Add your domain (e.g., `app.yourdomain.com`)
4. Update DNS records as instructed

---

## Monitoring and Logs

### Render Logs
- Dashboard → Your Service → **"Logs"** tab
- Real-time logs of all requests and errors
- Filter by time range

### Vercel Logs
- Dashboard → Your Project → **"Deployments"**
- Click any deployment to see build logs
- Runtime logs available in Functions tab

---

## Updating Your Deployment

### Backend Updates
```bash
# Make changes locally
git add .
git commit -m "Update backend"
git push
```
Render auto-deploys in ~2 minutes.

### Frontend Updates
```bash
# Make changes locally
git add .
git commit -m "Update frontend"
git push
```
Vercel auto-deploys in ~1 minute.

---

## Cost Summary

| Service | Free Tier | Paid Tier |
|---------|-----------|-----------|
| Render.com | 750 hrs/month, spins down | $7/month, always on |
| Vercel | 100 GB bandwidth | $20/month, unlimited |

**Recommended for production:**
- Render Starter: $7/month (no cold starts)
- Vercel Free: Usually sufficient for internal tools

---

## Quick Reference

### Backend URL
```
https://trace-annotation-api.onrender.com
```

### Frontend URL
```
https://trace-annotation-frontend.vercel.app
```

### Key Files to Update
- `backend/trace_api.py` - CORS settings
- Frontend `.env.production` - API URL
- Frontend API service file - Environment variable usage

### Essential Commands
```bash
# Test backend
curl https://YOUR-SERVICE.onrender.com/api/traces

# Deploy frontend
vercel --prod

# View logs
# Render: Dashboard → Service → Logs
# Vercel: Dashboard → Project → Deployments
```

---

## Need Help?

- **Render Docs:** https://render.com/docs
- **Vercel Docs:** https://vercel.com/docs
- **FastAPI CORS:** https://fastapi.tiangolo.com/tutorial/cors/
- **Vite Env Variables:** https://vitejs.dev/guide/env-and-mode.html
