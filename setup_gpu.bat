@echo off
echo ================================================================================
echo GPU Setup Script for NVIDIA GeForce RTX 3050
echo ================================================================================
echo.

echo Step 1: Checking current PyTorch installation...
python -c "import torch; print(f'PyTorch version: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}')" 2>nul
if errorlevel 1 (
    echo PyTorch not found or error occurred
    echo.
    echo Step 2: Installing CUDA-enabled PyTorch...
    echo This will install PyTorch with CUDA 11.8 support for your RTX 3050
    echo.
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
    echo.
) else (
    echo.
    echo Step 2: Checking if CUDA is enabled...
    python -c "import torch; exit(0 if torch.cuda.is_available() else 1)" 2>nul
    if errorlevel 1 (
        echo CUDA not available. Reinstalling PyTorch with CUDA support...
        pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
        echo.
    ) else (
        echo CUDA is already available!
        echo.
    )
)

echo Step 3: Verifying GPU detection...
python check_gpu.py
echo.

echo ================================================================================
echo Setup complete! Run the app with: streamlit run app_enhanced.py
echo ================================================================================
pause

