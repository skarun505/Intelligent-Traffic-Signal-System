# 🚀 Deployment Guide: Traffic Signal System

This guide explains how to run your Intelligent Traffic Signal System and make it accessible online.

## 🏃‍♂️ 1. Run Locally (Best for Webcam)

The easiest way to use the system is running it on your own computer.

### Step 1: Install Dependencies
Open a terminal in the project folder and run:
```bash
pip install -r requirements.txt
```

### Step 2: Start the App
Run the Flask application:
```bash
python app.py
```

### Step 3: Use the App
Open your browser and go to:
**http://localhost:5000**

---

## 🌐 2. Deploy Online (Share with Others)

There are two main ways to deploying online:

### Option A: Ngrok (Best for Live Demos)
**Why?** Allows you to show your **Live Webcam** detection to anyone online.
**How?** It creates a secure tunnel from your laptop to the internet.

1. **Download Ngrok**: [https://ngrok.com/download](https://ngrok.com/download)
2. **Start your App**: Run `python app.py` (ensure it's running on port 5000).
3. **Start Ngrok**: Open a new terminal and run:
   ```bash
   ngrok http 5000
   ```
4. **Share the Link**: Ngrok will give you a public URL (e.g., `https://a1b2-c3d4.ngrok-free.app`). Send this to anyone!

### Option B: Render.com (Permanent Cloud Hosting)
**Why?** Good for a permanent link, but **Live Webcam won't work** (only Video Uploads).
**Cost:** Free.

1. **GitHub**: Push this code to a GitHub repository.
2. **Sign Up**: Go to [render.com](https://render.com) and sign in.
3. **New Web Service**:
   - Connect your GitHub repo.
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app` (You may need to add `gunicorn` to requirements.txt).
4. **Deploy**: Click "Create Web Service".

**⚠️ Important Cloud Limitation:**
Cloud servers (Render, Heroku, AWS) **cannot accessing your local webcam**.
- **Live Camera Mode**: Will NOT work on Render.
- **Video Upload Mode**: WILL work fine.

---

## 📦 Requirements for Cloud
If deploying to Render, add `gunicorn` to your `requirements.txt`:
```bash
echo gunicorn >> requirements.txt
```
