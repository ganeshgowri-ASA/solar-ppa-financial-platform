# Deploying to Streamlit Cloud

Deploy your Solar PPA Financial Platform to Streamlit Cloud for free hosting with automatic HTTPS and continuous deployment.

## Prerequisites

- GitHub account
- Streamlit Cloud account (free at [streamlit.io/cloud](https://streamlit.io/cloud))
- Your repository forked or cloned

## Step 1: Prepare Your Repository

1. **Ensure required files exist:**
   - `requirements.txt` - Python dependencies
   - `src/app.py` - Main Streamlit application
   - `.streamlit/config.toml` - Streamlit configuration (optional)

2. **Create `.streamlit/config.toml` (optional):**

```toml
[theme]
primaryColor = "#FF6B35"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"

[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = true
```

3. **Commit and push changes:**

```bash
git add .
git commit -m "Prepare for Streamlit Cloud deployment"
git push origin main
```

## Step 2: Deploy to Streamlit Cloud

1. **Go to [share.streamlit.io](https://share.streamlit.io)**

2. **Sign in** with GitHub

3. **Click "New app"**

4. **Configure deployment:**
   - Repository: `your-username/solar-ppa-financial-platform`
   - Branch: `main`
   - Main file path: `src/app.py`

5. **Advanced settings** (click "Advanced settings"):
   - Python version: `3.11`
   - Add secrets (environment variables)

## Step 3: Configure Secrets

Add your API keys and sensitive configuration in Streamlit Cloud secrets:

```toml
# Navigate to: App settings > Secrets

NREL_API_KEY = "your_nrel_api_key"
OPENWEATHER_API_KEY = "your_openweather_key"
DATABASE_URL = "your_database_url"
SECRET_KEY = "your_secret_key"

[database]
host = "your-db-host"
port = 5432
name = "solar_ppa_db"
user = "your_db_user"
password = "your_db_password"
```

## Step 4: Deploy

Click **"Deploy!"** and wait for the build to complete (usually 2-5 minutes).

## Step 5: Access Your App

Your app will be available at: `https://your-app-name.streamlit.app`

## Continuous Deployment

Streamlit Cloud automatically redeploys when you push to your configured branch:

```bash
git add .
git commit -m "Update feature"
git push origin main
# App automatically redeploys!
```

## Custom Domain (Optional)

To use a custom domain:

1. Go to app settings
2. Click "Custom domain"
3. Follow instructions to configure DNS

## Monitoring & Logs

- **View logs**: Click "Manage app" > "Logs"
- **Restart app**: Click "Reboot app"
- **Analytics**: View usage stats in dashboard

## Troubleshooting

### Build Fails

- Check `requirements.txt` for correct versions
- Ensure Python version compatibility
- Review build logs for specific errors

### App Crashes

- Check logs for error messages
- Verify secrets are configured correctly
- Test locally before deploying

### Performance Issues

- Optimize data loading with caching
- Use `@st.cache_data` decorator
- Minimize external API calls

## Resources

- [Streamlit Cloud Documentation](https://docs.streamlit.io/streamlit-community-cloud)
- [Streamlit Secrets Management](https://docs.streamlit.io/streamlit-community-cloud/deploy-your-app/secrets-management)

---

**Next**: [Docker Deployment](docker.md)
