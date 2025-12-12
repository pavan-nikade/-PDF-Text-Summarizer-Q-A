#!/usr/bin/env python3
"""
GPU Status Checker
Checks GPU availability and provides detailed information.
"""

from utils.helpers import GPUHelper
import json

def main():
    print("=" * 60)
    print("GPU Status Check")
    print("=" * 60)
    print()
    
    # Get GPU status
    status = GPUHelper.check_gpu_availability()
    
    # Print formatted status string
    print("Status:")
    print(GPUHelper.get_gpu_status_string())
    print()
    
    # Print detailed information
    print("Detailed Information:")
    print("-" * 60)
    print(f"Available: {status['available']}")
    print(f"Device Name: {status.get('device_name', 'N/A')}")
    print(f"Device Count: {status.get('device_count', 0)}")
    print(f"Memory: {status.get('memory_gb', 0)} GB")
    print(f"CUDA Version: {status.get('cuda_version', 'N/A')}")
    
    if not status['available']:
        print(f"\nError: {status.get('error', 'Unknown error')}")
    
    print()
    print("=" * 60)
    
    # Try to import torch directly for additional info
    try:
        import torch
        print("\nPyTorch Information:")
        print("-" * 60)
        print(f"PyTorch Version: {torch.__version__}")
        print(f"CUDA Available: {torch.cuda.is_available()}")
        
        if torch.cuda.is_available():
            print(f"CUDA Version: {torch.version.cuda}")
            print(f"cuDNN Version: {torch.backends.cudnn.version()}")
            print(f"Number of GPUs: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                print(f"  GPU {i}: {torch.cuda.get_device_name(i)}")
                print(f"    Memory: {torch.cuda.get_device_properties(i).total_memory / 1024**3:.2f} GB")
        else:
            print("\nCUDA is not available. Possible reasons:")
            print("  1. No NVIDIA GPU installed")
            print("  2. CUDA drivers not installed")
            print("  3. PyTorch installed without CUDA support")
            print("  4. DLL loading error (Windows)")
            
    except ImportError:
        print("\nPyTorch is not installed or cannot be imported.")
    except Exception as e:
        print(f"\nError checking PyTorch: {e}")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
