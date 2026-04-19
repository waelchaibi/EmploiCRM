#!/usr/bin/env python
# Direct file inspection without running as subprocess

import sys
import os

# Add venv to path
venv_path = r'C:\Users\waelc\Desktop\dev\EmploiCRM\venv\Lib\site-packages'
if venv_path not in sys.path:
    sys.path.insert(0, venv_path)

try:
    import pandas as pd
    import xlrd
    from pathlib import Path
    
    file_path = r'C:\Users\waelc\Desktop\dev\EmploiCRM\RH.xls'
    
    # Use xlrd to get basic info first
    print("Using xlrd to inspect workbook...")
    workbook = xlrd.open_workbook(file_path, on_demand=True)
    
    print("\n" + "=" * 80)
    print("1. ALL SHEET NAMES IN WORKBOOK")
    print("=" * 80)
    sheet_names = workbook.sheet_names()
    for i, name in enumerate(sheet_names, 1):
        print(f"   {i}. {name}")
    
    # Now use pandas
    print("\n" + "=" * 80)
    print("2. PERSONNEL SHEET - COLUMNS AND DATA TYPES")
    print("=" * 80)
    
    df = pd.read_excel(file_path, sheet_name='PERSONNEL')
    
    print(f"\nShape: {df.shape[0]} rows × {df.shape[1]} columns\n")
    for col_name in df.columns:
        col_dtype = df[col_name].dtype
        print(f"   {col_name:<40} : {col_dtype}")
    
    print("\n" + "=" * 80)
    print("3. FIRST 5 ROWS OF PERSONNEL DATA")
    print("=" * 80)
    print()
    
    # Display first 5 rows nicely
    for idx, row in df.head().iterrows():
        print(f"Row {idx + 1}:")
        for col_name, value in row.items():
            print(f"   {col_name}: {value}")
        print()
    
    print("=" * 80)
    print("4. DATE COLUMNS INSPECTION")
    print("=" * 80)
    
    # Find datetime columns
    datetime_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
    
    if datetime_cols:
        print(f"\nDetected datetime columns: {datetime_cols}\n")
        for col in datetime_cols:
            print(f"   Column: '{col}'")
            print(f"   Data Type: {df[col].dtype}")
            print(f"   Sample values (first 5 non-null):")
            for idx, val in enumerate(df[col].dropna().head(5), 1):
                print(f"      {idx}. {val}")
            print()
    else:
        print("\n   No datetime columns automatically detected.")
        print("   Checking for columns with 'date' in name:\n")
        
        date_cols = [c for c in df.columns if 'date' in c.lower()]
        if date_cols:
            for col in date_cols:
                print(f"   Column: '{col}'")
                print(f"   Data Type: {df[col].dtype}")
                print(f"   Sample values (first 5 non-null):")
                for idx, val in enumerate(df[col].dropna().head(5), 1):
                    print(f"      {idx}. {val}")
                print()
        else:
            print("   No date-like columns found.")

except ImportError as e:
    print(f"Import Error: {e}")
    print("Required libraries: pandas, xlrd")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

# Keep the script alive for inspection
if __name__ == "__main__":
    pass
