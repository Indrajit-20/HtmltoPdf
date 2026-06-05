# Deploy HTML → PDF on Render.com

## Why Render and not Vercel?

| | Vercel | Render |
|---|---|---|
| Playwright / Chromium | ❌ Too large (300MB) | ✅ Supported |
| Docker support | ❌ No | ✅ Yes |
| Flask apps | ⚠️ Limited | ✅ Full support |
| Free tier | ✅ | ✅ |

---

## Step 1 — Push to GitHub

1. Go to github.com → New repository → name it `html2pdf`
2. Upload all these files (drag & drop into the repo page)
3. Click "Commit changes"

---

## Step 2 — Deploy on Render

1. Go to **render.com** → Sign up (free)
2. Click **"New +"** → **"Web Service"**
3. Click **"Connect a repository"** → connect your GitHub → select `html2pdf`
4. Render detects the `Dockerfile` automatically — leave all settings as default
5. Click **"Create Web Service"**

Render will:
- Pull your code
- Build the Docker image (takes ~3 min first time)
- Start your app

---

## Step 3 — Your live URL

Once deployed Render gives you a URL like:

```
https://html2pdf-converter.onrender.com
```

Share that link — anyone can upload HTML and download PDF.

---

## Free tier note

On Render's free tier, the app **sleeps after 15 minutes of inactivity**.
The first visit after sleep takes ~30 seconds to wake up. After that it's instant.

To avoid this, upgrade to Render's $7/month Starter plan.

---

## Files in this package

| File | Purpose |
|------|---------|
| `app.py` | Flask app (upload form + PDF conversion) |
| `Dockerfile` | Uses official Playwright image — Chromium included |
| `render.yaml` | Render auto-deploy config |
| `requirements.txt` | Python packages |
| `.gitignore` | Ignores temp files from git |
