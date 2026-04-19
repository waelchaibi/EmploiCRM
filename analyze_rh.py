#!/usr/bin/env python
# Quick analysis of RH.xls file

if __name__ == '__main__':
    import pandas as pd
    import os
    from pathlib import Path
    
    # File path
    file_path = Path(r'C:\Users\waelc\Desktop\dev\EmploiCRM\RH.xls')
    
    print(f"Checking file: {file_path}")
    print(f"File exists: {file_path.exists()}")
    print()
    
    if file_path.exists():
        try:
            # Load Excel file
            xls = pd.ExcelFile(file_path)
            
            print("=" * 80)
            print("1. ALL SHEET NAMES IN WORKBOOK")
            print("=" * 80)
            for i, sheet_name in enumerate(xls.sheet_names, 1):
                print(f"   {i}. {sheet_name}")
            
            print("\n")
            
            # Load PERSONNEL sheet if it exists
            if 'PERSONNEL' in xls.sheet_names:
                df = pd.read_excel(file_path, sheet_name='PERSONNEL')
                
                print("=" * 80)
                print("2. PERSONNEL SHEET - COLUMNS AND DATA TYPES")
                print("=" * 80)
                for col_name, col_dtype in df.dtypes.items():
                    print(f"   {col_name:<30} : {col_dtype}")
                
                print("\n")
                print("=" * 80)
                print("3. FIRST 5 ROWS OF PERSONNEL DATA")
                print("=" * 80)
                print(df.head().to_string())
                
                print("\n")
                print("=" * 80)
                print("4. DATE COLUMNS INSPECTION")
                print("=" * 80)
                
                # Find datetime columns
                date_columns = df.select_dtypes(include=['datetime64']).columns.tolist()
                
                if date_columns:
                    print(f"Detected datetime columns: {date_columns}")
                    for col in date_columns:
                        print(f"\n   Column: {col}")
                        print(f"   Type: {df[col].dtype}")
                        print(f"   Sample values:")
                        for idx, val in enumerate(df[col].dropna().head(5)):
                            print(f"      {idx+1}. {val}")
                else:
                    print("No datetime columns automatically detected.")
                    print("Checking for columns with 'date' in the name...")
                    
                    date_like_cols = [col for col in df.columns if 'date' in col.lower()]
                    if date_like_cols:
                        for col in date_like_cols:
                            print(f"\n   Column: {col}")
                            print(f"   Type: {df[col].dtype}")
                            print(f"   Sample values:")
                            for idx, val in enumerate(df[col].dropna().head(5)):
                                print(f"      {idx+1}. {val}")
                    else:
                        print("   No date-like columns found.")
                        
            else:
                print("ERROR: PERSONNEL sheet not found in workbook")
                print(f"Available sheets: {xls.sheet_names}")
                
        except Exception as e:
            print(f"ERROR reading file: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("File not found!")
