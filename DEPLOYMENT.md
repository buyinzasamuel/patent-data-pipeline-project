# Deploy to Hugging Face Spaces

Follow these steps to deploy the Patent Data Pipeline to Hugging Face Spaces:

## Prerequisites

1. **Hugging Face Account** - Create one at https://huggingface.co/join
2. **Git** - Installed on your system
3. **Hugging Face CLI** (optional but recommended):
   ```bash
   pip install huggingface-hub
   ```

## Step 1: Push to GitHub (Recommended)

First, push your project to GitHub so Hugging Face can pull from it:

```bash
# Initialize git repository (if not already done)
git init
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Add all files
git add .

# Commit
git commit -m "Patent Data Pipeline - Initial commit"

# Add GitHub as remote (replace with your repo URL)
git remote add origin https://github.com/YOUR_USERNAME/patent-data-pipeline.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 2: Create Hugging Face Space

### Option A: Using Hugging Face Web UI (Easiest)

1. Go to https://huggingface.co/spaces
2. Click **"Create new Space"**
3. Fill in the form:
   - **Repository name**: `patent-data-pipeline`
   - **License**: `mit`
   - **Space SDK**: `Docker` (for full control) or `Streamlit` (automatic)
   - **Private/Public**: Choose as desired
4. Click **"Create space"**
5. On the next screen, click **"Clone this repository"**
6. Push your code to the Space repository

### Option B: Using Hugging Face CLI

```bash
huggingface-cli login
# Enter your Hugging Face access token

# Create the space
huggingface-cli repo create patent-data-pipeline --type space --space-sdk streamlit

# Clone it
git clone https://huggingface.co/spaces/YOUR_USERNAME/patent-data-pipeline

# Copy your code into the cloned directory
cp -r ./* patent-data-pipeline/

# Push to Hugging Face
cd patent-data-pipeline
git add .
git commit -m "Initial Space setup"
git push
```

## Step 3: Configure Space (If Using Docker SDK)

Create a `Dockerfile` in the root directory:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run the pipeline to generate initial data
RUN python run_pipeline.py

# Expose Streamlit port
EXPOSE 7860

# Run Streamlit app
CMD ["streamlit", "run", "app.py", "--server.port=7860", "--server.address=0.0.0.0"]
```

Create `docker-compose.yml`:

```yaml
version: "3"
services:
  app:
    build: .
    ports:
      - "7860:7860"
    environment:
      - STREAMLIT_SERVER_PORT=7860
      - STREAMLIT_SERVER_ADDRESS=0.0.0.0
```

## Step 4: Set Up Secrets (Optional)

If you want to use the PatentsView API with credentials:

1. Go to Space Settings
2. Click **"Repository secrets"**
3. Add any environment variables needed

## Step 5: Wait for Build

Hugging Face will automatically:
1. Detect the `app.py` and `requirements.txt`
2. Install dependencies
3. Run the Streamlit app
4. Make it available at: `https://huggingface.co/spaces/YOUR_USERNAME/patent-data-pipeline`

## Step 6: View Your Space

Once the build is complete, your app will be live at:
```
https://huggingface.co/spaces/YOUR_USERNAME/patent-data-pipeline
```

You can share this link with anyone - they can access the dashboard without needing to install anything!

## Updating the Space

To update your Space with new code:

```bash
git add .
git commit -m "Update: [describe changes]"
git push
```

Hugging Face will automatically rebuild and redeploy.

## Troubleshooting

### App Takes Too Long to Load
- The pipeline runs on startup. For the first run, this may take 30+ seconds.
- Consider running the pipeline separately and committing the `patent_data.db` to the repo.

### Missing Dependencies
- Update `requirements.txt` and push again
- Hugging Face will reinstall all packages

### Port Issues
- Hugging Face automatically handles port mapping. Don't worry about port 8000 or 7860.

### Data Directory Errors
- Hugging Face uses `/app` as the working directory
- All relative paths in code should work correctly

## Production Deployment Checklist

- [ ] Commit `.gitignore` to avoid tracking large files
- [ ] Update `README.md` with your Space link
- [ ] Add a description to your Space (on Hugging Face)
- [ ] Test all dashboard pages
- [ ] Configure privacy settings (private/public)
- [ ] Add example screenshots to the README

## Reference

- Hugging Face Spaces: https://huggingface.co/docs/hub/spaces
- Streamlit docs: https://docs.streamlit.io/
- Docker docs: https://docs.docker.com/
