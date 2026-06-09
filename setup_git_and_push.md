# Git Setup and GitHub Push Instructions

## Step 1: Configure Git (if not already done)

Run these commands with YOUR information:

```powershell
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

Or for this repository only:

```powershell
cd "D:\Agentic AI\Data-Visualization"
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

## Step 2: Create Initial Commit

```powershell
cd "D:\Agentic AI\Data-Visualization"
git commit -m "Initial commit: Agentic AI Data Cleaning & Visualization Workflow"
```

## Step 3: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `agentic-ai-data-visualization` (or your preferred name)
3. Description: "Complete Agentic AI workflow for data cleaning and visualization - 100% free and open source"
4. Choose **Public** or **Private**
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click **Create repository**

## Step 4: Push to GitHub

After creating the repository, GitHub will show you commands. Use these:

```powershell
cd "D:\Agentic AI\Data-Visualization"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

**Replace:**
- `YOUR_USERNAME` with your GitHub username
- `YOUR_REPO_NAME` with the repository name you created

## Alternative: Using SSH (if you have SSH keys set up)

```powershell
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

## Quick All-in-One Script

After configuring git and creating the GitHub repo, run:

```powershell
cd "D:\Agentic AI\Data-Visualization"
git commit -m "Initial commit: Agentic AI Data Cleaning & Visualization Workflow"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```
