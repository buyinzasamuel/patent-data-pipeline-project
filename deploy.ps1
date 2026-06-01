param(
    [string]$HFUsername,
    [string]$SpaceName = "patent-data-pipeline",
    [string]$HFToken = $env:HF_TOKEN
)

Write-Host "Patent Data Pipeline - Hugging Face Space Deployment" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host ""

if (-not $HFUsername) {
    $HFUsername = Read-Host "Enter your Hugging Face username"
}

if (-not $HFToken) {
    Write-Host "Error: HF_TOKEN not set" -ForegroundColor Red
    Write-Host "Set it with: `$env:HF_TOKEN='your_token_here'" -ForegroundColor Yellow
    exit 1
}

$SpaceUrl = "https://huggingface.co/spaces/$HFUsername/$SpaceName"

Write-Host "Space Details:" -ForegroundColor Green
Write-Host "   Username: $HFUsername"
Write-Host "   Space: $SpaceName"
Write-Host "   URL: $SpaceUrl"
Write-Host ""

Write-Host "Logging in to Hugging Face..." -ForegroundColor Blue
huggingface-cli login --token $HFToken

Write-Host ""
Write-Host "Creating Hugging Face Space..." -ForegroundColor Blue
$createCmd = "huggingface-cli repo create $SpaceName --repo-type space --space_sdk docker --private"
Invoke-Expression $createCmd -ErrorAction SilentlyContinue
Write-Host "Space created (or already exists)" -ForegroundColor Green

Write-Host ""
Write-Host "Cloning Space repository..." -ForegroundColor Blue
$CloneDir = "${SpaceName}_hf"
if (Test-Path $CloneDir) {
    Remove-Item $CloneDir -Recurse -Force
}
$CloneUrl = "https://${HFUsername}:${HFToken}@huggingface.co/spaces/${HFUsername}/${SpaceName}"
git clone $CloneUrl $CloneDir
Set-Location $CloneDir

Write-Host ""
Write-Host "Copying project files..." -ForegroundColor Blue
Copy-Item ..\app.py . -Force
Copy-Item ..\run_pipeline.py . -Force
Copy-Item ..\schema.sql . -Force
Copy-Item ..\queries.sql . -Force
Copy-Item ..\requirements.txt . -Force
Copy-Item ..\Dockerfile . -Force
Copy-Item ..\README.md . -Force
Copy-Item ..\.gitignore . -Force

if (-not (Test-Path clean_data)) {
    New-Item clean_data -Type Directory | Out-Null
}
if (-not (Test-Path reports)) {
    New-Item reports -Type Directory | Out-Null
}

Write-Host ""
Write-Host "Configuring Git..." -ForegroundColor Blue
git config user.name "Patent Pipeline Bot"
git config user.email "patents@example.com"

Write-Host ""
Write-Host "Committing files..." -ForegroundColor Blue
git add .
try {
    git commit -m "Deploy: Patent Data Pipeline v1.0"
}
catch {
    Write-Host "No changes to commit or commit failed." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Pushing to Hugging Face Spaces..." -ForegroundColor Blue
git push -u origin main

Write-Host ""
Write-Host "==========================================================" -ForegroundColor Green
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Your Space is live at:" -ForegroundColor Cyan
Write-Host "   $SpaceUrl" -ForegroundColor Yellow
Write-Host ""
Write-Host "Features:" -ForegroundColor Cyan
Write-Host "   - Automatic pipeline execution"
Write-Host "   - Interactive Streamlit dashboard"
Write-Host "   - Patent analysis and visualizations"
Write-Host "   - Real-time report generation"
Write-Host ""
Write-Host "First load may take 1-2 minutes as the pipeline runs" -ForegroundColor Yellow
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Visit: $SpaceUrl"
Write-Host "2. Wait for build to complete"
Write-Host "3. Explore the dashboard!"
Write-Host ""
Write-Host "To update your Space:" -ForegroundColor Cyan
Write-Host "   cd $CloneDir"
Write-Host "   git add ."
Write-Host "   git commit -m Update: your message"
Write-Host "   git push"
Write-Host ""
