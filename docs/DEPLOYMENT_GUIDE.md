# WeatherStream Cloud Deployment Guide

This guide details how to host the **WeatherStream Environmental Intelligence Dashboard** online for **$0.00 zero cost** using modern cloud platforms.

---

## Deployment Options Matrix

| Platform | Cost | Setup Time | CI/CD on Git Push | Recommended Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Streamlit Community Cloud** | **$0.00 (Free)** | **2 minutes** | **Automatic** | **Primary & Recommended** |
| **Hugging Face Spaces** | **$0.00 (Free)** | 5 minutes | Automatic | AI/Data Portfolio Showcase |
| **Render (Web Service)** | **$0.00 (Free)** | 5 minutes | Automatic via Docker | Containerized Microservice |
| **Google Cloud Run** | **$0.00 (Free Tier)**| 10 minutes | Via GitHub Actions | Enterprise Scalable Container |

---

## Option 1: Streamlit Community Cloud (Recommended — 2 Minutes)

Streamlit Community Cloud is the official, completely free hosting platform provided by Snowflake/Streamlit. It connects directly to your GitHub repository and redeploys automatically whenever you push code.

### Step-by-Step Instructions

1. **Sign in to Streamlit Community Cloud**:
   - Navigate to [share.streamlit.io](https://share.streamlit.io).
   - Sign in using your GitHub account (`ChanakyaSreeHarshaG`).

2. **Create New Application**:
   - In the top right corner, click **"New app"** (or **"Create app"**).
   - Select **"I already have an app"**.

3. **Configure Repository Settings**:
   Fill in the three deployment fields:
   - **Repository**: `ChanakyaSreeHarshaG/WeatherStream`
   - **Branch**: `main`
   - **Main file path**: `src/dashboard/app.py`
   - **App URL** (Optional): Choose a custom subdomain (e.g., `weatherstream-india.streamlit.app`).

4. **Click "Deploy!"**:
   - Streamlit will read `requirements.txt`, install dependencies, and launch the application.
   - Within 60 seconds, your dashboard will be live with a public HTTPS URL!

### Optional: Connecting to a Live Cloud PostgreSQL (Supabase / Neon)
By default, if no external database is connected, WeatherStream automatically runs in high-fidelity **Demo Mode** (`⚠️ DEMO DATA`).
If you want to connect a live cloud PostgreSQL database (e.g., free tier on [Neon](https://neon.tech) or [Supabase](https://supabase.com)):
1. In your Streamlit Cloud app dashboard, click **Settings (⚙️)** $\to$ **Secrets**.
2. Paste your database credentials in TOML format:
   ```toml
   POSTGRES_HOST = "ep-xyz.us-east-2.aws.neon.tech"
   POSTGRES_PORT = 5432
   POSTGRES_DB = "weatherstream"
   POSTGRES_USER = "neondb_owner"
   POSTGRES_PASSWORD = "your-secure-password"
   ```
3. Click **Save**. The dashboard will instantly switch to live cloud lakehouse mode.

---

## Option 2: Hugging Face Spaces (Free Cloud Hosting)

Hugging Face provides free 2 vCPU / 16GB RAM hosting for Streamlit applications.

1. Go to [huggingface.co/spaces](https://huggingface.co/spaces) and click **"Create new Space"**.
2. **Space Name**: `weatherstream`
3. **License**: `mit` or `apache-2.0`
4. **Space SDK**: Select **Streamlit**.
5. **Space Hardware**: Free (CPU basic • 2 vCPU • 16GB).
6. Push your repository code to the Hugging Face Git remote, or configure GitHub Actions sync.

---

## Option 3: Docker Container Deployment (Render / Cloud Run)

For containerized cloud hosting, the repository includes a production-ready, multi-stage, non-root `Dockerfile`.

### Local Container Verification
```bash
# Build the production image
docker build -t weatherstream-dashboard:latest .

# Run the container locally on port 8501
docker run -p 8501:8501 weatherstream-dashboard:latest
```

### Deploying to Render (Free Tier)
1. Sign in to [render.com](https://render.com).
2. Click **New +** $\to$ **Web Service**.
3. Connect your GitHub repository `ChanakyaSreeHarshaG/WeatherStream`.
4. Select **Docker** environment.
5. Plan: **Free**.
6. Port: `8501`.
7. Click **Create Web Service**.

---

## Summary of Environment Configurations

| Environment Variable | Default | Purpose |
| :--- | :--- | :--- |
| `POSTGRES_HOST` | `localhost` | PostgreSQL host address |
| `POSTGRES_PORT` | `5432` | PostgreSQL serving port |
| `POSTGRES_DB` | `weatherstream` | Target database name |
| `POSTGRES_USER` | `weather_admin` | Database username |
| `POSTGRES_PASSWORD` | `weather_secret_pwd` | Database user password |
| `STREAMLIT_SERVER_PORT` | `8501` | Dashboard HTTP listening port |
| `STREAMLIT_SERVER_HEADLESS` | `true` | Headless execution mode |
