# Building Windows Executable for Dutch Pronunciation Tool

This guide explains how to create a standalone Windows executable (.exe) that bundles the entire Dutch Pronunciation Tool application.

## Prerequisites

- **Python 3.9 or higher** installed on Windows
- **All dependencies** from `requirements.txt`
- **PyInstaller** (will be installed during build process)

## Building on Windows

### Option 1: Using the Batch Script (Recommended)

1. Open Command Prompt or PowerShell
2. Navigate to the project directory:
   ```cmd
   cd path\to\Dutch_Pron_Tool
   ```

3. Run the build script:
   ```cmd
   build_windows.bat
   ```

4. Wait for the build to complete (this may take 5-10 minutes)

5. The executable will be in the `dist` folder:
   ```
   dist\DutchPronunciationTool.exe
   ```

### Option 2: Manual Build

1. **Create a virtual environment:**
   ```cmd
   python -m venv build_env
   build_env\Scripts\activate
   ```

2. **Install dependencies:**
   ```cmd
   pip install -r requirements.txt
   pip install pyinstaller
   ```

3. **Build the executable:**
   ```cmd
   pyinstaller dutch_pron_tool.spec --clean
   ```

4. **Find your executable:**
   ```
   dist\DutchPronunciationTool.exe
   ```

## Building on macOS/Linux (Cross-Platform)

While PyInstaller can only create executables for the OS it runs on, you can use these approaches:

### Option 1: Use GitHub Actions (Recommended - No Windows Machine Needed!)

If your code is on GitHub, you can use their free build servers:

1. **Push your code to GitHub:**
   ```bash
   git add .
   git commit -m "Add Windows build workflow"
   git push
   ```

2. **Automatic build:**
   - GitHub Actions will automatically build the .exe
   - Check the "Actions" tab on GitHub to monitor progress
   - Build takes 5-10 minutes

3. **Download the executable:**
   - Go to the "Actions" tab on GitHub
   - Click on the latest successful workflow run
   - Download the "DutchPronunciationTool-Windows" artifact
   - Extract the ZIP file - your .exe is inside!

4. **Create a release (optional):**
   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```
   - This creates a GitHub Release with the .exe attached
   - Users can download directly from the Releases page

**Pros:**
- ✅ No Windows machine or VM required
- ✅ Completely free for public repositories
- ✅ Builds automatically on every push
- ✅ Consistent build environment
- ✅ Can create releases automatically

**Setup:**
The workflow file is already configured at `.github/workflows/build-windows-exe.yml`

### Option 2: Use a Windows Virtual Machine

1. Set up a Windows VM (VirtualBox, VMware, Parallels)
2. Copy the project to the VM
3. Follow the "Building on Windows" instructions above

### Option 3: Use Wine (Advanced)

1. Install Wine on your system
2. Run the build script:
   ```bash
   chmod +x build_windows.sh
   ./build_windows.sh
   ```

Note: Wine compatibility may vary; using a VM is more reliable.

## Running the Executable

Once built, you can distribute the executable:

### For End Users:

1. **Copy the entire `dist` folder** to any Windows machine
   - The folder contains the .exe and all necessary dependencies
   
2. **Double-click `DutchPronunciationTool.exe`**
   - A console window will appear (showing Streamlit server logs)
   - Your default browser will open automatically
   - The application will be ready to use

3. **To close the application:**
   - Close the browser tab
   - Press Ctrl+C in the console window, or close it

### Important Notes:

- **First run may take 30-60 seconds** as the application unpacks dependencies
- **Firewall warning:** Windows may ask for network permissions (needed for local server)
- **No Python installation required** on the target machine
- **Portable:** The entire `dist` folder can be moved anywhere

## Customization

### Adding an Icon

1. Create or obtain a `.ico` file (icon for Windows)
2. Save it in the project (e.g., `assets/icon.ico`)
3. Edit `dutch_pron_tool.spec`:
   ```python
   icon='assets/icon.ico',  # Update this line
   ```
4. Rebuild the executable

### Reducing File Size

The executable may be large (500MB-2GB) due to ML models and libraries. To reduce size:

1. **Disable UPX compression** (if causing issues):
   - Edit `dutch_pron_tool.spec`: set `upx=False`

2. **Remove optional dependencies:**
   - Comment out unused models in `requirements.txt`
   - Remove corresponding hidden imports from `dutch_pron_tool.spec`

3. **Use lighter models:**
   - Use `faster-whisper` instead of `openai-whisper` (already configured)

### Creating a One-File Executable

By default, the spec creates a one-file executable. To create a one-folder distribution (faster startup):

Edit `dutch_pron_tool.spec`:
```python
exe = EXE(
    pyz,
    a.scripts,
    # Comment out these three lines:
    # a.binaries,
    # a.zipfiles,
    # a.datas,
    ...
)

# Add after exe:
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='DutchPronunciationTool'
)
```

## Troubleshooting

### Build Fails with "Module Not Found"

- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Add missing modules to `hidden_imports` in `dutch_pron_tool.spec`

### Executable Won't Start

- Check the console window for error messages
- Try running in a clean Windows environment
- Verify Python version compatibility (3.9-3.11 recommended)

### "Failed to execute script" Error

- Some antivirus software blocks PyInstaller executables
- Add an exception for the .exe file in your antivirus
- Rebuild with `--debug=all` flag for detailed logs

### Large File Size

- This is normal for ML applications with models
- See "Reducing File Size" section above
- Consider distributing via cloud storage or USB

### Browser Doesn't Open Automatically

- Manually navigate to: `http://localhost:8501`
- Check if another application is using port 8501

## Distribution Checklist

Before distributing your executable:

- [ ] Test on a clean Windows machine (no Python installed)
- [ ] Verify all features work (audio recording, TTS, STT, scoring)
- [ ] Include a README.txt with usage instructions
- [ ] Consider creating an installer (e.g., using Inno Setup or NSIS)
- [ ] Test with Windows Defender and common antivirus software
- [ ] Document any known limitations or system requirements

## System Requirements (for end users)

- **OS:** Windows 10 or later (64-bit)
- **RAM:** 4GB minimum, 8GB recommended
- **Storage:** 2-3GB free space
- **Audio:** Microphone for pronunciation practice
- **Network:** Internet connection for TTS services (optional)

## License & Distribution

Ensure you comply with the licenses of all included dependencies when distributing the executable. Key libraries to review:

- Streamlit (Apache 2.0)
- Whisper/Faster-Whisper (MIT)
- PyTorch (BSD)
- Other dependencies as listed in `requirements.txt`
