# 🚀 Complete Hugging Face Space Deployment Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Step-by-Step Deployment](#step-by-step-deployment)
3. [Automated Deployment](#automated-deployment)
4. [Troubleshooting](#troubleshooting)
5. [After Deployment](#after-deployment)

---

## Prerequisites

You need:

1. **Hugging Face Account** (free)
   - Sign up: https://huggingface.co/join
   - Username and password

2. **Hugging Face API Token**
   - Get it from: https://huggingface.co/settings/tokens
   - Create a token with "write" access to Spaces
   - Keep it safe! Don't share it

3. **Git** installed on your computer
   - https://git-scm.com/download

4. **Hugging Face CLI** (optional but recommended)
   ```bash
   pip install huggingface-hub
   ```

---

## Step-by-Step Deployment

### Step 1: Create a Hugging Face Space

1. Go to https://huggingface.co/spaces
2. Click **"Create new Space"** button
3. Fill in the form:
   - **Repository name**: `patent-data-pipeline`
   - **License**: `mit`
   - **Space SDK**: `Docker` (select this!)
   - **Space hardware**: `CPU` (free tier)
   - **Private/Public**: Choose public (so others can view)
4. Click **"Create space"**

### Step 2: Clone Your Space Repository

```bash
# Set your HF token as an environment variable
# On Windows:
set HF_TOKEN=your_hugging_face_token_here

# On macOS/Linux:
export HF_TOKEN="your_hugging_face_token_here"

# Clone the space repo
git clone https://YOUR_USERNAME:YOUR_TOKEN@huggingface.co/spaces/YOUR_USERNAME/patent-data-pipeline
cd patent-data-pipeline
```

### Step 3: Copy Project Files

Copy these files from your local patent-data-pipeline project to the cloned Space:

```bash
# From your project directory, copy:
cp app.py patent-data-pipeline/
cp run_pipeline.py patent-data-pipeline/
cp schema.sql patent-data-pipeline/
cp queries.sql patent-data-pipeline/
cp requirements.txt patent-data-pipeline/
cp Dockerfile patent-data-pipeline/
cp README.md patent-data-pipeline/
cp .gitignore patent-data-pipeline/

# Also create these directories
mkdir patent-data-pipeline/clean_data
mkdir patent-data-pipeline/reports
```

### Step 4: Update requirements.txt

Make sure your `requirements.txt` has all dependencies:

```txt
pandas>=2.0.0
requests>=2.31.0
streamlit>=1.28.0
plotly>=5.17.0
```

### Step 5: Configure Git and Push

```bash
cd patent-data-pipeline

# Configure git (if not already done)
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Add all files
git add .

# Commit
git commit -m "Deploy: Patent Data Pipeline v1.0"

# Push to Hugging Face
git push
```

### Step 6: Wait for Build

Hugging Face will automatically:
1. Detect the `Dockerfile`
2. Build the Docker image
3. Install dependencies from `requirements.txt`
4. Run the pipeline
5. Start Streamlit

**Build time: 5-10 minutes for first deployment**

### Step 7: Access Your Space

Your Space will be available at:
```
https://huggingface.co/spaces/YOUR_USERNAME/patent-data-pipeline
```

Visit the link and explore the dashboard!

---

## Automated Deployment

### Option A: PowerShell (Windows)

```powershell
# Set token
$env:HF_TOKEN = "your_hugging_face_token"

# Run deployment script
.\deploy.ps1 -HFUsername "your_username"
```

### Option B: Bash (macOS/Linux)

```bash
# Set token
export HF_TOKEN="your_hugging_face_token"

# Make script executable
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

---

## Troubleshooting

### Issue: Build fails with "Docker not found"

**Solution**: Hugging Face handles Docker automatically. If there's an error:
1. Check Space Settings → Logs
2. Look for error messages
3. Update `Dockerfile` and push again

### Issue: App takes forever to load

**Normal!** First load includes:
- Docker build
- Dependency installation
- Pipeline execution

Subsequent loads are faster.

### Issue: "No module named 'streamlit'"

**Solution**: 
- Check `requirements.txt` has `streamlit>=1.28.0`
- Run `git add .`, `git commit`, `git push`
- Space will rebuild

### Issue: Database errors

**Solution**:
- Delete `patent_data.db` if it exists locally
- Push without the database file
- Pipeline will recreate it on startup

### Issue: Out of memory

**Solution**:
- Check if you're using free CPU tier
- The project is optimized for free tier
- If issues persist, upgrade to a paid Space

---

## After Deployment

### Share Your Space

1. Copy the Space URL
2. Share on social media, resume, portfolio
3. Anyone can access it without installation!

### Update Your Space

Made changes? Push them:

```bash
cd patent-data-pipeline

git add .
git commit -m "Update: [describe changes]"
git push
```

Space automatically rebuilds!

### Monitor Your Space

Visit Space Settings to:
- Check build logs
- See runtime details
- Configure secrets (if needed)
- Set privacy settings

### Customize the Dashboard

Edit `app.py` to:
- Add more pages
- Change colors/themes
- Add new visualizations
- Add download buttons

Push changes and Space updates automatically!

---

## Project Files Explained

| File | What It Does |
|------|------------|
| `app.py` | Streamlit web dashboard - users see this |
| `run_pipeline.py` | Data collection, cleaning, analysis |
| `schema.sql` | SQLite database structure |
| `queries.sql` | 7 SQL analysis queries |
| `Dockerfile` | Tells Hugging Face how to run the app |
| `requirements.txt` | Python packages to install |
| `README.md` | Documentation for GitHub |
| `.gitignore` | Files to exclude from git |

---

## Environment Variables (Optional)

For advanced features, set in Space Settings → Repository secrets:

```
HF_TOKEN=your_token
API_KEY=your_api_key
```

Then access in Python:
```python
import os
api_key = os.getenv("API_KEY")
```

---

## Common Customizations

### Change Title/Colors

Edit top of `app.py`:
```python
st.set_page_config(
    page_title="My Patent Dashboard",  # Change this
    page_icon="🔬",  # Change emoji
)
```

### Add New Data Source

Edit `run_pipeline.py` - `fetch_patent_data()` function:
```python
def fetch_patent_data():
    # Change API URL or add CSV file reading
    ...
```

### Create New Analysis Page

Add to `app.py`:
```python
elif page == "My Custom Page":
    st.header("Custom Analysis")
    # Add your content
```

---

## Performance Tips

1. **Cache data** - Don't recompute
   - Use `@st.cache_data`
   
2. **Limit queries** - SQL queries can be slow
   - Add `LIMIT 100` to large queries
   
3. **Lazy loading** - Load data only when needed
   - Use tabs and expanders

4. **Optimize Dockerfile** - Smaller = faster builds
   - Use multi-stage builds
   - Cache dependencies

---

## What Happens On Startup

1. Hugging Face detects `Dockerfile`
2. Builds Docker image (installs everything)
3. Runs `app.py` via Streamlit
4. First load runs `run_pipeline.py`:
   - Fetches patent data
   - Cleans data
   - Creates SQLite database
   - Runs 7 SQL queries
   - Generates reports
4. Streamlit server starts on port 7860
5. Dashboard accessible at Space URL

---

## Need Help?

### Check Logs
- Space Settings → Logs tab
- Shows all build and runtime errors

### Common Issues
- **Port conflicts**: Hugging Face handles ports
- **File not found**: Check file paths are relative
- **Import errors**: Update requirements.txt

### Resources
- [Hugging Face Docs](https://huggingface.co/docs/hub/spaces)
- [Streamlit Docs](https://docs.streamlit.io/)
- [Docker Docs](https://docs.docker.com/)

---

## Success Checklist

- [ ] Hugging Face account created
- [ ] HF token obtained and saved
- [ ] Git installed and working
- [ ] Space created on Hugging Face
- [ ] All files copied to Space repo
- [ ] Git push completed
- [ ] Build finished successfully (check logs)
- [ ] Dashboard loads at Space URL
- [ ] Can see patent data on Overview page
- [ ] Charts and visualizations display
- [ ] Can download CSV reports

---

## Next Steps

1. ✅ Deploy to Hugging Face (you are here!)
2. 📊 Explore the dashboard
3. 🎨 Customize the design
4. 📈 Add more visualizations
5. 🔗 Share with others
6. 📚 Learn more about the data

---

**Congratulations! Your Patent Data Pipeline is now live on Hugging Face Spaces! 🎉**

Share your Space URL with:
- Your portfolio
- Resume/CV
- LinkedIn
- GitHub README
- Twitter/X
- Community forums

Enjoy your data engineering project!
