import pandas as pd
import os

file_path = r'C:\Users\waelc\Desktop\dev\EmploiCRM\RH.xls'

# Check if file exists
if not os.path.exists(file_path):
    print(f"File not found: {file_path}")
else:
    # Read Excel file
    xls = pd.ExcelFile(file_path)
    
    # 1. All sheet names
    print("=" * 60)
    print("1. ALL SHEET NAMES")
    print("=" * 60)
    for i, sheet in enumerate(xls.sheet_names, 1):
        print(f"  {i}. {sheet}")
    
    # 2. PERSONNEL sheet: column names and data types
    print("\n" + "=" * 60)
    print("2. PERSONNEL SHEET - COLUMN NAMES AND DATA TYPES")
    print("=" * 60)
    df_personnel = pd.read_excel(file_path, sheet_name='PERSONNEL')
    print("\nColumn Names and Data Types:")
    for col, dtype in df_personnel.dtypes.items():
        print(f"  {col}: {dtype}")
    
    # 3. First 5 rows of PERSONNEL data
    print("\n" + "=" * 60)
    print("3. FIRST 5 ROWS OF PERSONNEL DATA")
    print("=" * 60)
    print(df_personnel.head())
    
    # 4. Sample dates - show format and appearance
    print("\n" + "=" * 60)
    print("4. SAMPLE DATE COLUMNS")
    print("=" * 60)
    date_cols = df_personnel.select_dtypes(include=['datetime64']).columns.tolist()
    if date_cols:
        print(f"Date columns found: {date_cols}\n")
        for col in date_cols:
            print(f"Column: {col}")
            print(f"  Data type: {df_personnel[col].dtype}")
            print(f"  Sample values (first 5 non-null):")
            non_null = df_personnel[col].dropna().head(5)
            for val in non_null:
                print(f"    {val} (type: {type(val).__name__})")
    else:
        print("No datetime columns detected. Checking for date-like objects...")
        for col in df_personnel.columns:
            if 'date' in col.lower() or 'Date' in col:
                print(f"\nColumn: {col} (contains 'Date' in name)")
                print(f"  Data type: {df_personnel[col].dtype}")
                print(f"  Sample values (first 5 non-null):")
                non_null = df_personnel[col].dropna().head(5)
                for val in non_null:
                    print(f"    {val} (type: {type(val).__name__})")
