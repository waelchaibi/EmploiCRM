"""
Excel File Analyzer - Inspect RH.xls file structure and content
This script can be run with: python analyze_rh_complete.py
"""

def main():
    import pandas as pd
    import os
    from pathlib import Path
    
    file_path = Path(r'C:\Users\waelc\Desktop\dev\EmploiCRM\RH.xls')
    
    # Verify file exists
    if not file_path.exists():
        print(f"ERROR: File not found at {file_path}")
        return False
    
    try:
        # Load the Excel file
        xls_file = pd.ExcelFile(str(file_path))
        
        # === PART 1: List all sheet names ===
        print("\n" + "=" * 80)
        print("1. ALL SHEET NAMES IN RH.xls")
        print("=" * 80)
        
        sheet_names = xls_file.sheet_names
        for idx, sheet in enumerate(sheet_names, 1):
            print(f"   {idx:2d}. {sheet}")
        
        # === PART 2: Load PERSONNEL sheet and inspect columns ===
        if 'PERSONNEL' not in sheet_names:
            print(f"\nERROR: 'PERSONNEL' sheet not found!")
            print(f"Available sheets: {sheet_names}")
            return False
        
        print("\n" + "=" * 80)
        print("2. PERSONNEL SHEET - COLUMN NAMES AND DATA TYPES")
        print("=" * 80)
        
        df_personnel = pd.read_excel(file_path, sheet_name='PERSONNEL')
        
        print(f"\nSheet dimensions: {df_personnel.shape[0]} rows × {df_personnel.shape[1]} columns")
        print("\nColumn details:")
        print(f"{'Column Name':<40} {'Data Type':<20} {'Non-Null Count'}")
        print("-" * 70)
        
        for col_name in df_personnel.columns:
            dtype = str(df_personnel[col_name].dtype)
            non_null = df_personnel[col_name].notna().sum()
            print(f"{col_name:<40} {dtype:<20} {non_null}")
        
        # === PART 3: Show first 5 rows ===
        print("\n" + "=" * 80)
        print("3. FIRST 5 ROWS OF PERSONNEL DATA")
        print("=" * 80 + "\n")
        
        for row_idx in range(min(5, len(df_personnel))):
            print(f"ROW {row_idx + 1}:")
            print("-" * 70)
            for col_name in df_personnel.columns:
                value = df_personnel[col_name].iloc[row_idx]
                # Handle different types
                if pd.isna(value):
                    display_value = "NaN"
                elif hasattr(value, 'strftime'):  # datetime object
                    display_value = f"{value} (datetime)"
                else:
                    display_value = str(value)
                
                print(f"  {col_name:<38}: {display_value}")
            print()
        
        # === PART 4: Date columns inspection ===
        print("=" * 80)
        print("4. DATE COLUMNS INSPECTION")
        print("=" * 80)
        
        # Find columns with datetime dtype
        datetime_cols = df_personnel.select_dtypes(include=['datetime64']).columns.tolist()
        
        if datetime_cols:
            print(f"\n✓ Found {len(datetime_cols)} datetime column(s):\n")
            
            for col_name in datetime_cols:
                print(f"  Column: '{col_name}'")
                print(f"  Data Type: {df_personnel[col_name].dtype}")
                print(f"  Non-null count: {df_personnel[col_name].notna().sum()}")
                print(f"  Sample values (first 5 non-null):")
                
                sample_values = df_personnel[col_name].dropna().head(5)
                for idx, val in enumerate(sample_values, 1):
                    print(f"    {idx}. {val}  (type: {type(val).__name__})")
                print()
        else:
            print("\n✗ No datetime columns automatically detected.")
            print("\n  Checking for columns with 'date' in the name:\n")
            
            date_cols = [c for c in df_personnel.columns if 'date' in c.lower()]
            
            if date_cols:
                for col_name in date_cols:
                    print(f"  Column: '{col_name}'")
                    print(f"  Data Type: {df_personnel[col_name].dtype}")
                    print(f"  Non-null count: {df_personnel[col_name].notna().sum()}")
                    print(f"  Sample values (first 5 non-null):")
                    
                    sample_values = df_personnel[col_name].dropna().head(5)
                    for idx, val in enumerate(sample_values, 1):
                        print(f"    {idx}. {val}")
                    print()
            else:
                print("  No date-like columns found.")
        
        print("=" * 80)
        print("✓ Analysis complete!")
        print("=" * 80)
        return True
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
