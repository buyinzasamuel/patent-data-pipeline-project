#!/bin/bash

# Patent Data Pipeline - One-Click HF Space Deployment
# This script automates the entire deployment process to Hugging Face Spaces

set -e

echo "🚀 Patent Data Pipeline - Hugging Face Space Deployment"
echo "=========================================================="

# Check if HF token is set
if [ -z "$HF_TOKEN" ]; then
    echo "❌ Error: HF_TOKEN environment variable not set"
    echo "Please set your Hugging Face token:"
    echo "  export HF_TOKEN='your_token_here'"
    exit 1
fi

# Get username and space name
read -p "Enter your Hugging Face username: " HF_USERNAME
read -p "Enter Space name (default: patent-data-pipeline): " SPACE_NAME
SPACE_NAME=${SPACE_NAME:-patent-data-pipeline}

SPACE_URL="https://huggingface.co/spaces/$HF_USERNAME/$SPACE_NAME"
REPO_URL="https://huggingface.co/$HF_USERNAME/$SPACE_NAME"

echo ""
echo "📝 Space details:"
echo "   Username: $HF_USERNAME"
echo "   Space: $SPACE_NAME"
echo "   URL: $SPACE_URL"
echo ""

# Login to HF
echo "🔐 Logging in to Hugging Face..."
huggingface-cli login --token "$HF_TOKEN"

# Create space
echo ""
echo "🔨 Creating Hugging Face Space..."
huggingface-cli repo create "$SPACE_NAME" --type space --space-sdk docker --repo-type space --private false || echo "⚠️ Space may already exist, continuing..."

# Clone the space repo
echo ""
echo "📥 Cloning Space repository..."
CLONE_DIR="${SPACE_NAME}_hf"
rm -rf "$CLONE_DIR" 2>/dev/null || true
git clone https://$HF_USERNAME:$HF_TOKEN@huggingface.co/spaces/$HF_USERNAME/$SPACE_NAME "$CLONE_DIR"
cd "$CLONE_DIR"

# Copy files
echo ""
echo "📋 Copying project files..."
cp -v ../app.py .
cp -v ../run_pipeline.py .
cp -v ../schema.sql .
cp -v ../queries.sql .
cp -v ../requirements.txt .
cp -v ../Dockerfile .
cp -v ../README.md .
cp -v ../.gitignore .
mkdir -p clean_data reports
cp -v ../schema.sql . 2>/dev/null || true

# Create git config
echo ""
echo "🔧 Configuring Git..."
git config user.name "Patent Pipeline Bot"
git config user.email "patents@example.com"

# Add and commit
echo ""
echo "💾 Committing files..."
git add .
git commit -m "Deploy: Patent Data Pipeline v1.0" || echo "⚠️ Nothing to commit"

# Push
echo ""
echo "📤 Pushing to Hugging Face Spaces..."
git push -u origin main

# Done
echo ""
echo "=========================================================="
echo "✅ Deployment Complete!"
echo ""
echo "🎉 Your Space is live at:"
echo "   $SPACE_URL"
echo ""
echo "📊 Features:"
echo "   • Automatic pipeline execution"
echo "   • Interactive Streamlit dashboard"
echo "   • Patent analysis and visualizations"
echo "   • Real-time report generation"
echo ""
echo "⏳ First load may take 1-2 minutes as the pipeline runs"
echo ""
echo "Next steps:"
echo "1. Visit: $SPACE_URL"
echo "2. Wait for build to complete"
echo "3. Explore the dashboard!"
echo ""
echo "To update your Space:"
echo "   cd $CLONE_DIR"
echo "   git add ."
echo "   git commit -m 'Update: [your message]'"
echo "   git push"
echo ""
