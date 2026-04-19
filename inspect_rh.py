#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'C:\Users\waelc\Desktop\dev\EmploiCRM\venv\Lib\site-packages')

import pandas as pd
import os

file_path = r'C:\Users\waelc\Desktop\dev\EmploiCRM\RH.xls'

if not os.path.exists(file_path):
    print(f"File not found: {file_path}")
    sys.exit(1)

try:
    xls = pd.ExcelFile(file_path)
    
    print("=" * 70)
    print("1. ALL SHEET NAMES")
    print("=" * 70)
    for i, sheet in enumerate(xls.sheet_names, 1):
        print(f"  {i}. {sheet}")
    
    if 'PERSONNEL' in xls.sheet_names:
        df_personnel = pd.read_excel(file_path, sheet_name='PERSONNEL')
        
        print("\n" + "=" * 70)
        print("2. PERSONNEL SHEET - COLUMN NAMES AND DATA TYPES")
        print("=" * 70)
        for col, dtype in df_personnel.dtypes.items():
            print(f"  {col}: {dtype}")
        
        print("\n" + "=" * 70)
        print("3. FIRST 5 ROWS OF PERSONNEL DATA")
        print("=" * 70)
        pd.set_option('display.max_columns', None)
        pd.set_option('display.max_colwidth', None)
        pd.set_option('display.width', None)
        print(df_personnel.head())
        
        print("\n" + "=" * 70)
        print("4. SAMPLE DATE COLUMNS")
        print("=" * 70)
        date_cols = df_personnel.select_dtypes(include=['datetime64']).columns.tolist()
        
        if date_cols:
            print(f"Datetime columns found: {date_cols}\n")
            for col in date_cols:
                print(f"  Column: {col}")
                print(f"    Data type: {df_personnel[col].dtype}")
                print(f"    Sample values:")
                non_null = df_personnel[col].dropna().head(5)
                for val in non_null:
                    print(f"      {val}")
        else:
            print("No datetime columns detected automatically.")
            print("Checking for date-like columns by name...")
            found_any = False
            for col in df_personnel.columns:
                if 'date' in col.lower():
                    found_any = True
                    print(f"\n  Column: {col}")
                    print(f"    Data type: {df_personnel[col].dtype}")
                    print(f"    Sample values:")
                    non_null = df_personnel[col].dropna().head(5)
                    for val in non_null:
                        print(f"      {val}")
            if not found_any:
                print("  No date-like columns found by name.")
    else:
        print("ERROR: PERSONNEL sheet not found in workbook")
        
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
