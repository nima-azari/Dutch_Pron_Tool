# GitHub Actions Workflows

This directory contains automated workflows for the Dutch Pronunciation Tool.

## Available Workflows

### `build-windows-exe.yml` - Windows Executable Builder

Automatically builds a Windows .exe file using PyInstaller on GitHub's servers.

**Triggers:**
- Push to `main`, `master`, or `develop` branches
- Pull requests to `main` or `master`
- Creating tags starting with `v` (e.g., `v1.0.0`)
- Manual trigger from GitHub Actions tab

**What it does:**
1. Sets up Python 3.10 on Windows
2. Installs all dependencies
3. Builds executable using PyInstaller
4. Creates distribution package with README
5. Uploads build as downloadable artifact (kept for 30 days)
6. Creates GitHub Release if triggered by a version tag

**How to use:**

1. **Automatic build on push:**
   ```bash
   git add .
   git commit -m "Update code"
   git push
   ```
   - Check Actions tab on GitHub
   - Download artifact when build completes

2. **Manual build:**
   - Go to Actions tab on GitHub
   - Select "Build Windows Executable" workflow
   - Click "Run workflow"
   - Select branch and click "Run workflow"

3. **Create a release:**
   ```bash
   git tag v1.0.0
   git commit -m "Release v1.0.0"
   git push origin v1.0.0
   ```
   - Build runs automatically
   - Creates a GitHub Release with .exe attached
   - Users can download from Releases page

**Build artifacts:**
- Name: `DutchPronunciationTool-Windows`
- Contains: Complete `dist/` folder with .exe and dependencies
- Retention: 30 days
- Download: Actions → Workflow run → Artifacts section

**Requirements:**
- Public repository (free)
- Or private repository with GitHub Actions minutes

**Cost:**
- Free for public repositories
- Private repos: Uses GitHub Actions minutes (2,000 free/month)

## Benefits of GitHub Actions

✅ No Windows machine needed  
✅ Consistent, reproducible builds  
✅ Automatic builds on every commit  
✅ Version releases with downloadable .exe  
✅ Build history and logs  
✅ Can build on multiple OS simultaneously  

## Troubleshooting

**Build fails:**
- Check the workflow run logs in Actions tab
- Ensure `requirements.txt` has all dependencies
- Verify `dutch_pron_tool.spec` is correct

**Artifact not available:**
- Artifacts expire after 30 days
- Trigger a new build manually or push code

**Release not created:**
- Ensure you pushed a tag starting with `v`
- Check repository permissions
- Verify `GITHUB_TOKEN` has release permissions

## Customization

Edit `.github/workflows/build-windows-exe.yml` to:
- Change Python version
- Add more build targets (macOS, Linux)
- Modify artifact retention period
- Add testing before build
- Upload to external storage

## Examples

**Standard workflow:**
```bash
# Make changes
git add .
git commit -m "Add new feature"
git push

# Wait for build (check Actions tab)
# Download artifact from GitHub
```

**Release workflow:**
```bash
# Create release version
git tag -a v1.2.0 -m "Release version 1.2.0"
git push origin v1.2.0

# Automatic:
# - Build runs
# - Release created
# - .exe attached to release
# Users download from Releases page
```
