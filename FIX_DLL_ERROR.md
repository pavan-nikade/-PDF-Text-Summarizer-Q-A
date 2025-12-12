# Fixing PyTorch DLL Error on Windows

## The Problem
```
OSError: [WinError 1114] A dynamic link library (DLL) initialization routine failed.
Error loading "c10.dll" or one of its dependencies.
```

## Solutions (Try in Order)

### Solution 1: Install Visual C++ Redistributables (MOST COMMON FIX)

1. **Install the Visual C++ Redistributable:**
   - The file `vc_redist.x64.exe` is in your project folder
   - Double-click it to install, OR
   - Download from: https://aka.ms/vs/17/release/vc_redist.x64.exe

2. **Restart your computer** after installation

3. **Try running the app again:**
   ```bash
   streamlit run app_enhanced.py
   ```

### Solution 2: Reinstall PyTorch with Clean Environment

```bash
# Uninstall PyTorch completely
pip uninstall torch torchvision torchaudio -y

# Clear pip cache
pip cache purge

# Reinstall PyTorch CPU version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Verify
python -c "import torch; print(torch.__version__)"
```

### Solution 3: Check Antivirus/Security Software

1. **Temporarily disable Windows Defender** or your antivirus
2. **Add exception** for your Python environment folder:
   - `C:\Users\pavan\Downloads\conda\envs\pdf-summarizer\`
3. Try running again

### Solution 4: Use Alternative Backend (Workaround)

The code has been updated to handle torch import failures gracefully. If torch fails to load, the app will:
- Use CPU mode automatically
- Show a warning message
- Continue to work (though slower)

### Solution 5: Use Conda Instead of Pip

```bash
# If using conda environment
conda install pytorch cpuonly -c pytorch
```

### Solution 6: Check System Requirements

Ensure you have:
- Windows 10/11 (64-bit)
- Visual C++ Redistributables 2015-2022
- At least 4GB RAM
- Python 3.8-3.11

## Quick Test

Run this to test if PyTorch loads:
```bash
python -c "import torch; print('Success!')"
```

If it fails, try Solution 1 first (install VC++ Redistributables).

## Still Having Issues?

1. Check Windows Event Viewer for detailed error messages
2. Try running as Administrator
3. Check if other Python apps using PyTorch work
4. Consider using WSL2 (Windows Subsystem for Linux) as an alternative


