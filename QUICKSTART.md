# 🚀 Quick Start - Vercel Deployment

## Files Created

✅ `/api/predict.py` - Main serverless prediction endpoint
✅ `/api/_utils/model_loader.py` - Model downloading and caching
✅ `/api/_utils/services/` - Copied from backend/services
✅ `/api/_utils/utils/` - Copied from backend/utils
✅ `/api/_utils/coin_detection/` - Copied from coin_detection
✅ `vercel.json` - Vercel configuration
✅ `requirements.txt` - Python dependencies
✅ `.vercelignore` - Files to exclude from deployment
✅ `.env.example` - Environment variable template
✅ `.gitattributes` - Git LFS configuration
✅ `DEPLOYMENT.md` - Full deployment guide
✅ Updated `frontend/script.js` API URL to `/api/predict`

---

## Next Steps (IMPORTANT!)

### 1. Install Vercel CLI
```bash
npm install -g vercel
```

### 2. Upload Your Models to GitHub Releases

Your models are TOO LARGE for Vercel (750MB):
1. Create a GitHub repository for this project
2. Create a Release (tag: v1.0)
3. Upload these files to the release:
   - `backend/models/ham10000_model.keras` (750MB)
   - `backend/models/fitzpatrick_model.keras` (22MB)
   - `backend/models/tabular_model.pkl` (0.7MB)

### 3 Set Environment Variables

Copy `.env.example` to `.env` and add your model URLs:
```env
HAM10000_MODEL_URL=https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/ham10000_model.keras
FITZPATRICK_MODEL_URL=https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/fitzpatrick_model.keras
TABULAR_MODEL_URL=https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/tabular_model.pkl
```

### 4. Test Locally
```bash
cd c:\Chinmay\skincacnerfinalshishi\skincancer
vercel dev
```

Open `http://localhost:3000` and test the full workflow.

### 5. Deploy to Production
```bash
vercel --prod
```

### 6. Configure Vercel Environment Variables

After deployment:
1. Go to vercel.com → Your Project → Settings → Environment Variables
2. Add the three model URLs
3. Redeploy

---

## Important Notes

⚠️ **Vercel Free Tier has 10s timeout** - Your app needs 60s for model loading
   - You'll likely need **Vercel Pro** ($20/month) for this to work
   - OR split: Frontend on Vercel Free, Backend on Railway/Render

⚠️ **First request will be SLOW** (~40-70 seconds)
   - The 750MB model must download first
   - Subsequent requests are fast (cached)

⚠️ **3GB memory limit** - May need optimization if exceeded

---

## Architecture

```
Vercel Deployment:
├── Frontend (Static)
│   ├── /frontend/index.html
│   ├── /frontend/script.js (API URL: /api/predict)
│   └── /frontend/style.css
│
└── Backend (Serverless Function)
    ├── /api/predict.py
    │   - Handles POST requests
    │   - Loads models from external URLs
    │   - Caches in /tmp
    │   - Returns JSON response
    │
    └── /api/_utils/
        ├── model_loader.py (downloads models)
        ├── services/ (ABCD, GradCAM, etc.)
        └── coin_detection/ (lesion measurement)
```

---

## Troubleshooting

**"Cannot find module"**
→ Check that all services are copied to `/api/_utils/`

**"Timeout exceeded"**
→ Upgrade to Vercel Pro OR use faster model hosting

**"Out of memory"**
→ Optimize image processing or upgrade plan

**API returns 404**
→ Check `vercel.json` routes configuration

---

For detailed instructions, see `DEPLOYMENT.md`
