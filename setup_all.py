#!/usr/bin/env python3
"""
Virtual Environment Setup for RH EMPLOI Platform
Run this to set up everything at once
"""

import os
import sys
import subprocess
from pathlib import Path

def run_cmd(cmd, description):
    """Run a command and report status"""
    print(f"\n[*] {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, cwd=PROJECT_ROOT)
        print(f"✅ {description} - OK")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED")
        print(f"Error: {e}")
        return False

PROJECT_ROOT = Path(__file__).parent

print("=" * 70)
print("RH EMPLOI Platform - Complete Setup")
print("=" * 70)

# Step 1: Create venv
if not (PROJECT_ROOT / "venv").exists():
    if not run_cmd(f"{sys.executable} -m venv venv", "Creating virtual environment"):
        sys.exit(1)
else:
    print("\n[*] Virtual environment already exists, skipping...")

# Step 2: Upgrade pip
if not run_cmd(
    f"{PROJECT_ROOT}/venv/Scripts/python -m pip install --upgrade pip",
    "Upgrading pip"
):
    sys.exit(1)

# Step 3: Install requirements
if not run_cmd(
    f"{PROJECT_ROOT}/venv/Scripts/pip install -r requirements.txt",
    "Installing dependencies"
):
    sys.exit(1)

# Step 4: Create __init__.py files
print("\n[*] Creating package __init__.py files...")
packages = [
    "src",
    "src/etl",
    "src/kpi",
    "src/models",
    "src/export",
    "src/utils",
    "tests",
]

for pkg in packages:
    init_file = PROJECT_ROOT / pkg / "__init__.py"
    if not init_file.exists():
        init_file.touch()
        print(f"  ✓ {pkg}/__init__.py")

print("\n" + "=" * 70)
print("✅ SETUP COMPLETE!")
print("=" * 70)
print("""
Next steps:

1. ACTIVATE the virtual environment:
   
   On Windows CMD:
   venv\\Scripts\\activate.bat
   
   On PowerShell:
   .\\venv\\Scripts\\Activate.ps1
   
   On Linux/Mac:
   source venv/bin/activate

2. RUN the Streamlit app:
   streamlit run app.py

3. UPLOAD your RH.xlsx file via the dashboard

That's it! 🚀
""")
