# Install CUDA-enabled PyTorch for RTX 3050

## Current Status
✅ NVIDIA Driver: Installed  
✅ GPU Detected: NVIDIA GeForce RTX 3050  
❌ PyTorch: CPU-only version (needs CUDA support)

## Quick Install

Run this command to install CUDA-enabled PyTorch:

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## Step-by-Step Instructions

### 1. Uninstall Current PyTorch (CPU version)
```bash
pip uninstall torch torchvision torchaudio
```

### 2. Install CUDA-enabled PyTorch
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**Note:** This installs PyTorch with CUDA 11.8 support, which is compatible with your RTX 3050.

### 3. Verify Installation
```bash
python check_gpu.py
```

You should see:
```
✓ CUDA is available!
✓ Number of GPUs: 1
GPU 0: NVIDIA GeForce RTX 3050
```

### 4. Test GPU Computation
```bash
python -c "import torch; x = torch.randn(1000, 1000).cuda(); print('GPU test passed!')"
```

## Alternative: Use Setup Script

Windows users can run:
```bash
setup_gpu.bat
```

This script will:
- Check current PyTorch installation
- Install CUDA-enabled PyTorch if needed
- Run GPU verification

## After Installation

1. **Restart the app:**
   ```bash
   streamlit run app_enhanced.py
   ```

2. **Check GPU status in app:**
   - Sidebar should show "🎮 GPU Detected"
   - Settings tab → GPU Information should show your RTX 3050

3. **Enable GPU in sidebar:**
   - Check "Use GPU (if available)" checkbox

## Expected Performance Improvement

After GPU setup:
- **Summarization:** 7-8x faster (90s → 12s for 20 pages)
- **Q&A:** 5-6x faster (8s → 1.5s per answer)
- **Overall:** Much smoother experience!

## Troubleshooting

### If installation fails:
1. Make sure you're in the virtual environment:
   ```bash
   venv\Scripts\activate  # Windows
   ```

2. Upgrade pip:
   ```bash
   python -m pip install --upgrade pip
   ```

3. Try installing without cache:
   ```bash
   pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

### If GPU still not detected:
1. Verify NVIDIA driver: `nvidia-smi`
2. Restart your computer
3. Check Windows Device Manager → Display adapters → NVIDIA GeForce RTX 3050

## Need Help?

Run diagnostics:
```bash
python check_gpu.py
```

This will show exactly what's missing and how to fix it.

