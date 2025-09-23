#!/usr/bin/env python3
"""
Smart Logistics Analytics Platform - Setup Script
Creates virtual environment, installs dependencies, and verifies installation
"""

import subprocess
import sys
import os
import platform
from pathlib import Path

def print_header():
    """Print setup header"""
    print("🚚 Smart Logistics AI Chatbot - Setup")
    print("=" * 60)

def check_python_version():
    """Check if Python version is compatible"""
    print("\n🐍 Checking Python version...")
    
    if sys.version_info < (3, 8):
        print(f"❌ Python {sys.version_info.major}.{sys.version_info.minor} detected")
        print("   This application requires Python 3.8 or higher")
        print("   Please upgrade Python and try again")
        return False
    else:
        print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} - Compatible")
        return True

def get_venv_paths():
    """Get virtual environment paths based on OS"""
    venv_dir = Path("venv")
    
    if platform.system() == "Windows":
        python_exe = venv_dir / "Scripts" / "python.exe"
        pip_exe = venv_dir / "Scripts" / "pip.exe"
        activate_script = venv_dir / "Scripts" / "activate.bat"
    else:
        python_exe = venv_dir / "bin" / "python"
        pip_exe = venv_dir / "bin" / "pip"
        activate_script = venv_dir / "bin" / "activate"
    
    return python_exe, pip_exe, activate_script

def create_virtual_environment():
    """Create a virtual environment"""
    print("\n🏗️ Creating virtual environment...")
    
    venv_dir = Path("venv")
    
    # Remove existing venv if it exists
    if venv_dir.exists():
        print("   Removing existing virtual environment...")
        import shutil
        shutil.rmtree(venv_dir)
    
    try:
        subprocess.check_call([sys.executable, "-m", "venv", "venv"])
        print("✅ Virtual environment created successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error creating virtual environment: {e}")
        return False

def install_requirements():
    """Install required packages in virtual environment"""
    print("\n📦 Installing required packages in virtual environment...")
    
    if not os.path.exists('requirements.txt'):
        print("❌ requirements.txt not found")
        return False
    
    python_exe, pip_exe, _ = get_venv_paths()
    
    if not python_exe.exists():
        print("❌ Virtual environment not found. Please create it first.")
        return False
    
    try:
        # Upgrade pip first
        subprocess.check_call([str(python_exe), "-m", "pip", "install", "--upgrade", "pip"])
        
        # Install requirements
        subprocess.check_call([
            str(python_exe), "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ All packages installed successfully in virtual environment")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing packages: {e}")
        print("   Try activating venv and running: pip install -r requirements.txt")
        return False

def verify_data_files():
    """Verify sample dataset files exist"""
    print("\n📊 Verifying sample dataset...")
    
    required_files = [
        'sample-dataset/orders.csv',
        'sample-dataset/fleet_logs.csv',
        'sample-dataset/warehouse_logs.csv',
        'sample-dataset/feedback.csv',
        'sample-dataset/external_factors.csv',
        'sample-dataset/clients.csv',
        'sample-dataset/drivers.csv',
        'sample-dataset/warehouses.csv'
    ]
    
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            # Check file size
            size = os.path.getsize(file_path)
            if size > 0:
                print(f"✅ {file_path} ({size:,} bytes)")
            else:
                print(f"⚠️ {file_path} (empty file)")
                missing_files.append(file_path)
        else:
            print(f"❌ {file_path} (missing)")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n⚠️ {len(missing_files)} files are missing or empty")
        print("   The application may not work correctly without sample data")
        return False
    else:
        print(f"\n✅ All {len(required_files)} data files verified")
        return True

def test_imports():
    """Test if all required packages can be imported in virtual environment"""
    print("\n🧪 Testing package imports in virtual environment...")
    
    python_exe, _, _ = get_venv_paths()
    
    if not python_exe.exists():
        print("❌ Virtual environment not found")
        return False
    
    required_packages = [
        ('streamlit', 'Streamlit web framework'),
        ('pandas', 'Data manipulation library'),
        ('plotly', 'Interactive plotting library'),
        ('numpy', 'Numerical computing library'),
        ('matplotlib', 'Plotting library'),
        ('seaborn', 'Statistical visualization')
    ]
    
    failed_imports = []
    
    for package, description in required_packages:
        try:
            result = subprocess.run([
                str(python_exe), "-c", f"import {package}"
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ {package} - {description}")
            else:
                print(f"❌ {package} - {description}")
                failed_imports.append(package)
        except Exception as e:
            print(f"❌ {package} - {description} (Error: {e})")
            failed_imports.append(package)
    
    if failed_imports:
        print(f"\n❌ {len(failed_imports)} packages failed to import")
        print("   Try reinstalling requirements in virtual environment")
        return False
    else:
        print(f"\n✅ All {len(required_packages)} packages imported successfully")
        return True

def create_sample_config():
    """Create a sample configuration file"""
    print("\n⚙️ Creating sample configuration...")
    
    config_content = """# Smart Logistics Analytics Configuration
# Copy this to .env for environment-specific settings

# Application Settings
ENVIRONMENT=development
DEBUG=True

# AI Settings (Optional)
# OPENAI_API_KEY=your_openai_api_key_here
# ENABLE_AI_INSIGHTS=True

# Performance Settings
CACHE_TTL=3600
MAX_ROWS_DISPLAY=1000

# UI Settings
THEME=light
"""
    
    try:
        with open('config.sample', 'w') as f:
            f.write(config_content)
        print("✅ Sample configuration created: config.sample")
        return True
    except Exception as e:
        print(f"❌ Error creating config: {e}")
        return False

def offer_to_start():
    """Ask user if they want to start the chatbot"""
    print("\n🎬 Setup complete! Would you like to start the AI chatbot now?")
    response = input("   Enter 'y' to start chatbot, or any other key to skip: ").lower().strip()
    
    if response == 'y':
        print("\n🚀 Starting AI chatbot...")
        try:
            python_exe, _, _ = get_venv_paths()
            subprocess.run([str(python_exe), "run.py"])
        except Exception as e:
            print(f"❌ Error starting chatbot: {e}")

def print_next_steps():
    """Print next steps for the user"""
    python_exe, _, activate_script = get_venv_paths()
    
    print("\n" + "=" * 60)
    print("🎉 SETUP COMPLETE!")
    print("=" * 60)
    print("\n🚀 Next Steps:")
    print(f"   1. Start the AI chatbot: {python_exe} run.py")
    print("   2. Or activate venv and use Streamlit directly:")
    if platform.system() == "Windows":
        print(f"      {activate_script}")
        print("      streamlit run app.py")
    else:
        print(f"      source {activate_script}")
        print("      streamlit run app.py")
    print("   3. Open http://localhost:8501 in your browser")
    print("   4. Ask questions like 'Why were deliveries delayed in Mumbai yesterday?'")
    print("\n📚 Documentation:")
    print("   • README.md - Complete documentation")
    print("   • config.sample - Configuration options")
    print("\n💡 Tips:")
    print("   • Virtual environment is located in ./venv/")
    print("   • Ask questions in natural language to the AI chatbot")
    print("   • Try the sample questions in the sidebar for quick testing")
    print("   • Use specific entities like city names, client names, time periods")
    print("=" * 60)

def main():
    """Main setup function"""
    print_header()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create virtual environment
    if not create_virtual_environment():
        print("\n❌ Failed to create virtual environment")
        sys.exit(1)
    
    # Install requirements in virtual environment
    if not install_requirements():
        print("\n❌ Package installation failed")
        sys.exit(1)
    
    # Test imports in virtual environment
    if not test_imports():
        print("\n❌ Some packages are not working correctly")
        print("   Try reinstalling requirements in virtual environment")
        sys.exit(1)
    
    # Verify data files
    data_ok = verify_data_files()
    if not data_ok:
        print("\n⚠️ Some data files are missing")
        print("   The application will still work but may show limited data")
    
    # Create sample config
    create_sample_config()
    
    # Print next steps
    print_next_steps()
    
    # Offer to start chatbot
    if data_ok:
        offer_to_start()

if __name__ == "__main__":
    main()
