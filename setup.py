"""
Setup and installation guide for PDF Summarizer & Q&A Generator.
Run this to verify installation and download required models.
"""

import sys
import subprocess
import importlib.util
from pathlib import Path


def check_python_version():
    """Check if Python version meets requirements."""
    version_info = sys.version_info
    print(f"✓ Python {version_info.major}.{version_info.minor}.{version_info.micro} detected")
    
    if version_info.major < 3 or (version_info.major == 3 and version_info.minor < 8):
        print("❌ Error: Python 3.8+ required")
        return False
    return True


def check_package(package_name, import_name=None):
    """Check if a package is installed."""
    if import_name is None:
        import_name = package_name
    
    spec = importlib.util.find_spec(import_name)
    if spec is None:
        print(f"❌ {package_name} not installed")
        return False
    else:
        print(f"✓ {package_name} installed")
        return True


def install_requirements():
    """Install requirements from requirements.txt."""
    print("\n📦 Installing requirements...")
    requirements_path = Path(__file__).parent / "requirements.txt"
    
    if not requirements_path.exists():
        print("❌ requirements.txt not found")
        return False
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_path)
        ])
        print("✓ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False


def download_models():
    """Download required models for the application."""
    print("\n📥 Downloading required models...")
    
    models_to_download = {
        'sentence-transformers/all-MiniLM-L6-v2': 'Embedding Model',
        'facebook/bart-large-cnn': 'BART Summarization Model',
        'deepset/roberta-base-squad2': 'RoBERTa Q&A Model',
    }
    
    for model_id, model_name in models_to_download.items():
        print(f"\n  Downloading {model_name}...")
        try:
            if 'sentence-transformers' in model_id:
                from sentence_transformers import SentenceTransformer
                SentenceTransformer(model_id)
            else:
                from transformers import AutoModel, AutoTokenizer
                AutoModel.from_pretrained(model_id)
                AutoTokenizer.from_pretrained(model_id)
            print(f"  ✓ {model_name} downloaded")
        except Exception as e:
            print(f"  ⚠️  Warning downloading {model_name}: {e}")
            print(f"     Models will be downloaded on first use")


def verify_installation():
    """Verify that all required packages are installed."""
    print("\n🔍 Verifying installation...")
    
    required_packages = [
        ('streamlit', 'streamlit'),
        ('PyPDF2', 'PyPDF2'),
        ('pdfplumber', 'pdfplumber'),
        ('transformers', 'transformers'),
        ('torch', 'torch'),
        ('sentence-transformers', 'sentence_transformers'),
        ('nltk', 'nltk'),
        ('spacy', 'spacy'),
        ('numpy', 'numpy'),
        ('pandas', 'pandas'),
    ]
    
    all_installed = True
    for package_name, import_name in required_packages:
        if not check_package(package_name, import_name):
            all_installed = False
    
    return all_installed


def main():
    """Main setup function."""
    print("=" * 60)
    print("📄 PDF Summarizer & Q&A Generator - Setup Script")
    print("=" * 60)
    
    # Check Python version
    print("\n1️⃣  Checking Python version...")
    if not check_python_version():
        print("\n❌ Setup failed: Python 3.8+ required")
        return False
    
    # Install requirements
    print("\n2️⃣  Installing dependencies...")
    if not install_requirements():
        print("\n⚠️  Manual installation may be required")
        return False
    
    # Verify installation
    print("\n3️⃣  Verifying installation...")
    if not verify_installation():
        print("\n⚠️  Some packages may not be properly installed")
        return False
    
    # Download models
    print("\n4️⃣  Preparing models...")
    download_models()
    
    # Success
    print("\n" + "=" * 60)
    print("✅ Setup completed successfully!")
    print("=" * 60)
    
    print("\n📌 Next steps:")
    print("   Run: streamlit run app.py")
    print("   Then open: http://localhost:8501 in your browser")
    
    print("\n💡 Tips:")
    print("   - First run may take longer as models are loaded")
    print("   - GPU support available if CUDA is installed")
    print("   - For issues, check README.md troubleshooting section")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
