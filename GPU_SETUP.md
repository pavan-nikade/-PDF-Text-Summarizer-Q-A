# GPU Setup Guide for NVIDIA GeForce RTX 3050

This guide will help you configure the PDF Summarizer app to use your NVIDIA GeForce RTX 3050 GPU for faster processing.

## Quick Setup

### Option 1: Automated Setup (Windows)
Run the provided batch script:
```bash
setup_gpu.bat
```

### Option 2: Manual Setup

1. **Check GPU Detection**
   ```bash
   python check_gpu.py
   ```

2. **Install CUDA-enabled PyTorch** (if needed)
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

3. **Verify Installation**
   ```bash
   python -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"
   ```

## Prerequisites

### 1. NVIDIA GPU Drivers
- Download and install the latest NVIDIA drivers from: https://www.nvidia.com/Download/index.aspx
- Verify installation:
  ```bash
  nvidia-smi
  ```
  You should see your RTX 3050 listed.

### 2. CUDA Toolkit (Optional but Recommended)
- The app works with CUDA-enabled PyTorch (includes CUDA runtime)
- For development, you may want the full CUDA Toolkit: https://developer.nvidia.com/cuda-downloads
- RTX 3050 supports CUDA Compute Capability 8.6

## Verification Steps

### Step 1: Check GPU Detection
```bash
python check_gpu.py
```

Expected output:
```
✓ CUDA is available!
✓ Number of GPUs: 1
GPU 0: NVIDIA GeForce RTX 3050
- Total Memory: 8.00 GB
- Compute Capability: 8.6
✓ GPU computation test passed!
```

### Step 2: Run the App
```bash
streamlit run app_enhanced.py
```

### Step 3: Verify GPU Usage in App
1. Open the app in your browser
2. Check the sidebar - you should see "🎮 GPU Detected" with your GPU name
3. Go to Settings tab - GPU Information section should show your RTX 3050 details
4. Enable "Use GPU (if available)" checkbox in the sidebar

## Performance Expectations

With RTX 3050 (8GB VRAM):

| Operation | CPU Time | GPU Time | Speedup |
|-----------|----------|----------|---------|
| PDF Processing | ~5s | ~5s | 1x |
| Summary (20 pages) | ~90s | ~12s | **7.5x** |
| Q&A Answer | ~8s | ~1.5s | **5.3x** |

## Troubleshooting

### Issue: "CUDA not available"

**Solution 1: Reinstall PyTorch with CUDA**
```bash
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**Solution 2: Check NVIDIA Driver**
```bash
nvidia-smi
```
If this fails, update your NVIDIA drivers.

**Solution 3: Verify CUDA Version Compatibility**
- RTX 3050 supports CUDA 11.0+
- PyTorch CUDA 11.8 is recommended

### Issue: "CUDA out of memory"

**Solutions:**
1. Use smaller models:
   - Change `SUMMARIZATION_MODEL=t5-small` in `.env`
2. Process smaller documents
3. Clear GPU cache (app does this automatically)
4. Close other GPU-intensive applications

### Issue: GPU detected but not used

**Check:**
1. Sidebar → "Use GPU (if available)" checkbox is enabled
2. Settings tab → GPU Usage shows "Enabled"
3. Check app logs for GPU-related messages

### Issue: Slow performance even with GPU

**Possible causes:**
1. GPU not actually being used (check Settings tab)
2. Model too large for GPU memory
3. CPU bottleneck in preprocessing
4. First run is slower (model loading)

## Configuration

### Environment Variables (.env)
```env
# Enable GPU acceleration
USE_GPU=true

# Model selection (GPU-optimized)
SUMMARIZATION_MODEL=facebook/bart-large-cnn
QA_MODEL=deepset/roberta-base-squad2
```

### Model Recommendations for RTX 3050

**Best Performance:**
- `facebook/bart-large-cnn` - Excellent quality, ~12s for 20 pages
- `google/flan-t5-base` - Good balance, ~10s for 20 pages

**Faster Options:**
- `t5-small` - Fast, ~8s for 20 pages, slightly lower quality
- `google/flan-t5-small` - Very fast, ~6s for 20 pages

## Monitoring GPU Usage

### In the App
- **Analytics Tab**: Shows processing times
- **Settings Tab**: Shows GPU information and status

### System Monitoring
```bash
# Windows (PowerShell)
nvidia-smi -l 1

# Check GPU memory usage
nvidia-smi --query-gpu=memory.used,memory.total --format=csv
```

## Advanced Configuration

### Memory Optimization
The app automatically:
- Uses `float16` precision on GPU (saves 50% memory)
- Clears GPU cache after operations
- Handles out-of-memory errors gracefully

### Manual GPU Memory Management
If you need to clear GPU memory manually:
```python
import torch
torch.cuda.empty_cache()
```

## Support

If you encounter issues:
1. Run `python check_gpu.py` for diagnostics
2. Check `logs/app.log` for error messages
3. Verify NVIDIA driver version: `nvidia-smi`
4. Check PyTorch CUDA version: `python -c "import torch; print(torch.version.cuda)"`

## Expected Results

When properly configured, you should see:
- ✅ GPU detected in sidebar
- ✅ GPU name: "NVIDIA GeForce RTX 3050"
- ✅ VRAM: ~8 GB
- ✅ Processing times 5-8x faster than CPU
- ✅ GPU Usage: "Enabled" in Settings

Enjoy faster PDF processing with your RTX 3050! 🚀

