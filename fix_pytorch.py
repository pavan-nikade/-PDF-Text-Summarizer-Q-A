"""
Fix PyTorch DLL loading issues on Windows.
This script reinstalls PyTorch with proper dependencies.
"""

import subprocess
import sys
import os

def run_command(cmd):
    """Run a command and return the result."""
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def main():
    print("=" * 70)
    print("PyTorch DLL Fix Script for Windows")
    print("=" * 70)
    print()
    
    print("Step 1: Uninstalling existing PyTorch...")
    success, output = run_command(f"{sys.executable} -m pip uninstall torch torchvision torchaudio -y")
    if success:
        print("✓ PyTorch uninstalled")
    else:
        print(f"⚠ Warning: {output}")
    
    print("\nStep 2: Installing PyTorch CPU version (recommended for stability)...")
    # Install CPU-only version which is more stable on Windows
    cmd = f"{sys.executable} -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu"
    success, output = run_command(cmd)
    
    if success:
        print("✓ PyTorch installed successfully")
    else:
        print(f"✗ Installation failed: {output}")
        print("\nTrying alternative: Installing from PyPI...")
        cmd = f"{sys.executable} -m pip install torch torchvision torchaudio"
        success, output = run_command(cmd)
        if success:
            print("✓ PyTorch installed from PyPI")
        else:
            print(f"✗ Installation failed: {output}")
            return False
    
    print("\nStep 3: Verifying installation...")
    try:
        import torch
        print(f"✓ PyTorch version: {torch.__version__}")
        print(f"✓ CUDA available: {torch.cuda.is_available()}")
        print("\n✅ PyTorch is working correctly!")
        return True
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        print("\n⚠ Please try the following:")
        print("1. Install Visual C++ Redistributables:")
        print("   - Download from: https://aka.ms/vs/17/release/vc_redist.x64.exe")
        print("   - Or run: vc_redist.x64.exe (if in project folder)")
        print("2. Restart your terminal/IDE")
        print("3. Try running this script again")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


