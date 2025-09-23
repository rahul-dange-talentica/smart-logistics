#!/usr/bin/env python3
"""
Smart Logistics Analytics Platform Runner
Launches the Streamlit application using virtual environment
"""

import subprocess
import sys
import os
import platform
from pathlib import Path

def get_venv_paths():
    """Get virtual environment paths based on OS"""
    venv_dir = Path("venv")
    
    if platform.system() == "Windows":
        python_exe = venv_dir / "Scripts" / "python.exe"
        activate_script = venv_dir / "Scripts" / "activate.bat"
    else:
        python_exe = venv_dir / "bin" / "python"
        activate_script = venv_dir / "bin" / "activate"
    
    return python_exe, activate_script

def check_virtual_environment():
    """Check if virtual environment exists and is set up"""
    python_exe, activate_script = get_venv_paths()
    
    if not python_exe.exists():
        print("❌ Virtual environment not found")
        print("   Please run: python setup.py")
        return False
    
    print("✅ Virtual environment found")
    return True

def check_requirements():
    """Check if required packages are installed in virtual environment"""
    python_exe, _ = get_venv_paths()
    
    if not python_exe.exists():
        return False
    
    required_packages = ['streamlit', 'pandas', 'plotly', 'numpy']
    
    for package in required_packages:
        try:
            result = subprocess.run([
                str(python_exe), "-c", f"import {package}"
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ Missing required package: {package}")
                print("   Please run: python setup.py")
                return False
        except Exception as e:
            print(f"❌ Error checking package {package}: {e}")
            return False
    
    print("✅ All required packages are installed in virtual environment")
    return True

def check_data_files():
    """Check if sample dataset files exist"""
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
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ Missing required data files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    else:
        print("✅ All required data files found")
        return True

def main():
    """Main function to run the application"""
    print("🚚 Smart Logistics AI Chatbot")
    print("=" * 50)
    
    # Check virtual environment
    if not check_virtual_environment():
        sys.exit(1)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check data files
    if not check_data_files():
        print("\n💡 Make sure the sample-dataset folder contains all required CSV files")
        sys.exit(1)
    
    python_exe, _ = get_venv_paths()
    
    print("\n🚀 Starting Streamlit application with virtual environment...")
    print("🤖 AI Chatbot will open in your default browser")
    print("🔗 URL: http://localhost:8501")
    print("\n⏹️  Press Ctrl+C to stop the application")
    print("=" * 50)
    
    try:
        # Run streamlit using virtual environment python
        subprocess.run([
            str(python_exe), "-m", "streamlit", "run", "app.py",
            "--server.port=8501",
            "--server.address=localhost"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error running application: {e}")
        print(f"   Try running: {python_exe} -m streamlit run app.py")
        sys.exit(1)

if __name__ == "__main__":
    main()
