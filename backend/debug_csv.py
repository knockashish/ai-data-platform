# Diagnostic script to check CSV column alignment issues
# Run this in your backend directory to debug the profiling error

import pandas as pd
import csv
import os

def diagnose_csv_columns(file_path="FL_Mental health_sample.csv"):
    """
    Diagnose CSV column structure and identify potential issues
    """
    print("🔍 CSV COLUMN DIAGNOSTIC")
    print("=" * 50)
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    # 1. Check raw file structure
    print("\n1️⃣ RAW FILE STRUCTURE:")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            first_line = f.readline().strip()
            print(f"First line: {first_line[:100]}...")
            
            # Count commas in first line
            comma_count = first_line.count(',')
            print(f"Comma count in header: {comma_count}")
            
            # Read second line
            second_line = f.readline().strip()
            second_comma_count = second_line.count(',')
            print(f"Comma count in data row: {second_comma_count}")
            
            if comma_count != second_comma_count:
                print(f"⚠️ WARNING: Header and data have different column counts!")
    
    except Exception as e:
        print(f"❌ Error reading raw file: {e}")
    
    # 2. Parse with CSV reader
    print("\n2️⃣ CSV READER ANALYSIS:")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            csv_reader = csv.reader(f)
            header = next(csv_reader)
            data_row = next(csv_reader)
            
            print(f"Header columns: {len(header)}")
            print(f"Data columns: {len(data_row)}")
            
            print(f"\nFirst 10 headers: {header[:10]}")
            print(f"First 10 data values: {data_row[:10]}")
            
            # Look for problematic column names
            problematic = []
            for i, col in enumerate(header):
                if not col.strip():
                    problematic.append(f"Empty column at index {i}")
                elif ',' in col:
                    problematic.append(f"Comma in column name '{col}' at index {i}")
                elif '"' in col:
                    problematic.append(f"Quote in column name '{col}' at index {i}")
            
            if problematic:
                print(f"\n⚠️ PROBLEMATIC COLUMNS:")
                for issue in problematic:
                    print(f"   - {issue}")
            else:
                print(f"\n✅ No obvious column issues detected")
                
    except Exception as e:
        print(f"❌ Error with CSV reader: {e}")
    
    # 3. Pandas analysis
    print("\n3️⃣ PANDAS ANALYSIS:")
    try:
        # Try different read methods
        print("Attempting standard read...")
        df1 = pd.read_csv(file_path, encoding='utf-8')
        print(f"✅ Standard read successful: {df1.shape}")
        print(f"Columns: {list(df1.columns)[:10]}")
        
        # Check for specific problematic columns
        date_like_columns = [col for col in df1.columns if 'date' in col.lower()]
        print(f"\nDate-like columns found: {date_like_columns}")
        
        # Check if any date columns have issues
        for col in date_like_columns:
            sample_values = df1[col].dropna().head(5).tolist()
            print(f"   {col}: {sample_values}")
            
            # Try to parse as dates
            try:
                pd.to_datetime(df1[col], errors='raise')
                print(f"   ✅ {col} can be parsed as dates")
            except Exception as date_error:
                print(f"   ⚠️ {col} cannot be parsed as dates: {date_error}")
        
    except Exception as e:
        print(f"❌ Error with pandas read: {e}")
    
    # 4. Schema comparison (if you have access to the session data)
    print("\n4️⃣ SCHEMA COMPARISON:")
    print("To compare with your schema, check the backend logs for:")
    print("   - Expected column names from schema")
    print("   - Actual column names from CSV")
    print("   - Any mismatches or missing columns")
    
    print("\n" + "=" * 50)
    print("🔧 RECOMMENDED FIXES:")
    print("1. Check for extra spaces in column names")
    print("2. Verify date column names match exactly")
    print("3. Ensure no hidden characters in headers")
    print("4. Check for columns that were renamed in schema editor")

if __name__ == "__main__":
    # Run the diagnostic
    diagnose_csv_columns()
    
    # Also provide the fix
    print("\n🛠️ APPLYING FIX:")
    print("The enhanced data profiling service now includes:")
    print("✅ Better error handling for missing date columns")
    print("✅ Fallback loading without date parsing")
    print("✅ Column alignment verification")
    print("✅ Missing column creation")
    print("✅ Extra column removal")
    print("\nReplace your data_profiling_service.py with the fixed version!")