# 🚀 Deploying SkinScan to Vercel - Complete Guide

## Overview

This guide will help you deploy your skin cancer detection application to Vercel for free. The application uses serverless functions for the backend and static hosting for the frontend.

---

## Prerequisites

- GitHub account (for model hosting)
- Vercel account (sign up at [vercel.com](https://vercel.com))
- Node.js installed (for Vercel CLI)
- Git installed
- Your model files ready

---

## Step 1: Upload Models to GitHub Releases

Your main model file (`ham10000_model.keras`) is **750MB**, which is too large for Vercel deployment. We'll host it externally on GitHub Releases.

### Option A: Using GitHub Releases (Recommended)

1. **Create a GitHub Repository** (if you don't have one):
   ```bash
   cd c:\Chinmay\skincacnerfinalshishi\skincancer
   git init
   git add .
   git commit -m "Initial commit"
   ```

2. **Create a new repository on GitHub.com** and push:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git branch -M main
   git push -u origin main
   ```

3. **Install Git LFS** for large files:
   ```bash
   git lfs install
   git lfs track "*.keras"
   git lfs track "*.pkl"
   git add .gitattributes
   git commit -m "Add Git LFS tracking"
   ```

4. **Upload model files**:
   ```bash
   cd backend/models
   git add ham10000_model.keras fitzpatrick_model.keras tabular_model.pkl
   git commit -m "Add model files"
   git push
   ```

5. **Create a Release**:
   - Go to your GitHub repository
   - Click "Releases" → "Create a new release"
   - Tag: `v1.0`
   - Upload the three model files:
     - `ham10000_model.keras`
     - `fitzpatrick_model.keras`
     - `tabular_model.pkl`
   - Publish release

6. **Get the URLs**: Right-click on each file in the release and copy the download URL. They should look like:
   ```
   https://github.com/USERNAME/REPO/releases/download/v1.0/ham10000_model.keras
   https://github.com/USERNAME/REPO/releases/download/v1.0/fitzpatrick_model.keras
   https://github.com/USERNAME/REPO/releases/download/v1.0/tabular_model.pkl
   ```

### Option B: Using Google Drive (Alternative)

1. Upload models to Google Drive
2. Make them publicly accessible
3. Get direct download links:
   - Share the file → "Anyone with link can view"
   - Use format: `https://drive.google.com/uc?export=download&id=FILE_ID`

---

## Step 2: Install Vercel CLI

```bash
npm install -g vercel
```

---

## Step 3: Configure Environment Variables

1. **Copy `.env.example` to `.env`**:
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env`** and add your model URLs:
   ```env
   HAM10000_MODEL_URL=https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/ham10000_model.keras
   FITZPATRICK_MODEL_URL=https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/fitzpatrick_model.keras
   TABULAR_MODEL_URL=https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/tabular_model.pkl
   ```

---

## Step 4: Test Locally

Before deploying, test with Vercel dev server:

```bash
cd c:\Chinmay\skincacnerfinalshishi\skincancer
vercel dev
```

- Frontend:open `http://localhost:3000`
- API should be accessible at `http://localhost:3000/api/predict`
- Test the full workflow: patient info → image upload → analysis

**Expected behavior**:
- First request will be slow (downloading 750MB model)
- Subsequent requests will be fast (cached in `/tmp`)

---

## Step 5: Deploy to Vercel

### Interactive Deployment

```bash
vercel
```

Answer the prompts:
- **Set up and deploy?** `Y`
- **Which scope?** Select your account
- **Link to existing project?** `N`
- **Project name?** `skincancer` (or your preferred name)
- **Directory with code?** `./` (current directory)
- **Override settings?** `N`

### Set Environment Variables in Vercel

After deployment, configure the production environment variables:

1. Go to [vercel.com/dashboard](https://vercel.com/dashboard)
2. Select your project
3. Go to **Settings** → **Environment Variables**
4. Add the following variables:
   - Name: `HAM10000_MODEL_URL`
     Value: `https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/ham10000_model.keras`
   - Name: `FITZPATRICK_MODEL_URL`
     Value: `https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/fitzpatrick_model.keras`
   - Name: `TABULAR_MODEL_URL`
     Value: `https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/v1.0/tabular_model.pkl`

### Production Deployment

```bash
vercel --prod
```

---

## Step 6: Verify Deployment

1. **Open your deployed URL**: Vercel will provide a URL like `https://skincancer-xyz.vercel.app`

2. **Test the application**:
   - Fill out patient information (Page 1)
   - Upload test images (Page 2)
   - Check results display correctly (Page 3)

3. **Check function logs**:
   - Go to Vercel Dashboard → Your Project → Deployments
   - Click on the latest deployment → Functions → `api/predict.py`
   - View logs to debug any issues

---

## Troubleshooting

### Issue: Function timeout (60 seconds exceeded)

**Cause**: Model download is too slow

**Solutions**:
- Use a faster CDN (Cloudflare R2, AWS S3)
- Reduce model size (quantization, pruning)
- Upgrade to Vercel Pro (300s timeout)

### Issue: Out of memory

**Cause**: Models + processing exceeds 3GB

**Solutions**:
- Optimize image processing (reduce resolution)
- Use smaller models
- Upgrade to Vercel Pro (higher memory)

### Issue: CORS errors

**Cause**: Frontend and API on different domains

**Solution**: The API already includes CORS headers; check browser console for specific errors

### Issue: 404 on API endpoint

**Cause**: Routing configuration issue

**Solution**: Verify `vercel.json` routes are correct

---

## Performance Optimization

### Cold Start Performance

**First request** (cold start):
- Downloads 750MB model: ~30-60 seconds (depends on connection)
- Model loading: ~5-10 seconds
- **Total**: ~40-70 seconds

**Subsequent requests** (warm):
- Models cached in memory: ~2-5 seconds
- Much faster!

### Tips to Reduce Cold Starts

1. **Keep functions warm**: Use a cron job to ping the API every 5 minutes
2. **Optimize model size**: Use model quantization to reduce from 750MB to ~200MB
3. **Split models**: Load only what's needed for each request
4. **Use Vercel Pro**: Longer function duration and better caching

---

## Costs

### Vercel Free Tier Limits

- **Bandwidth**: 100GB/month
- **Function Duration**: 10s (Hobby) → **You need Pro for 60s**
- **Function Executions**: Unlimited
- **Deployments**: Unlimited

### Recommended Plan

For this application, you'll likely need **Vercel Pro** ($20/month):
- 60s function timeout (required for large models)
- 3GB function memory
- 1TB bandwidth

**Alternative**: Keep frontend on Vercel Free, deploy backend to Railway/Render/Fly.io

---

## Continuous Deployment

Vercel automatically redeploys when you push to GitHub:

1. **Connect GitHub repository**:
   - Vercel Dashboard → Your Project → Settings → Git
   - Connect to your GitHub repo

2. **Push changes**:
   ```bash
   git add .
   git commit -m "Update feature"
   git push
   ```

3. **Auto-deploy**: Vercel detects the push and deploys automatically

---

## Custom Domain (Optional)

1. Go to Vercel Dashboard → Your Project → Settings → Domains
2. Add your custom domain (e.g., `skincancer.yourdomain.com`)
3. Update DNS records as instructed by Vercel
4. Wait for SSL certificate to provision (~24 hours)

---

## Next Steps

- ✅ Test all features on production
- ✅ Monitor function logs for errors
- ✅ Set up analytics (Vercel Analytics)
- ✅ Configure custom domain
- ✅ Set up monitoring/alerts
- ✅ Optimize models for faster loading

---

## Support

If you encounter issues:
1. Check Vercel function logs
2. Test locally with `vercel dev`
3. Review [Vercel Python documentation](https://vercel.com/docs/functions/serverless-functions/runtimes/python)
4. Contact Vercel support

---

**🎉 Congratulations! Your skin cancer detection app is now live on Vercel!**
