# session_recovery.py - Quick script to recover lost sessions

import os
import glob
import json
from datetime import datetime

def find_recent_csv_files():
    """Find recently uploaded CSV files"""
    temp_dir = "../temp"
    if not os.path.exists(temp_dir):
        print("❌ Temp directory not found")
        return []
    
    csv_files = glob.glob(os.path.join(temp_dir, "*.csv"))
    
    # Sort by modification time (most recent first)
    csv_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    
    print(f"📁 Found {len(csv_files)} recent CSV files:")
    for i, file_path in enumerate(csv_files[:5]):  # Show top 5
        mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        print(f"  {i+1}. {file_name} ({file_size:,} bytes, modified: {mtime})")
    
    return csv_files

def create_emergency_session(csv_file_path):
    """Create an emergency session for a CSV file"""
    try:
        import pandas as pd
        
        # Extract file ID from filename (UUID part)
        file_name = os.path.basename(csv_file_path)
        file_id = file_name.replace('.csv', '')
        
        print(f"\n🚨 Creating emergency session for file_id: {file_id}")
        
        # Basic file info
        file_size = os.path.getsize(csv_file_path)
        original_name = "FL_Mental health_sample.csv"  # Adjust if different
        
        # Quick CSV analysis
        df = pd.read_csv(csv_file_path, nrows=10)  # Just first 10 rows for analysis
        
        print(f"📊 CSV Analysis:")
        print(f"   - Shape: {df.shape}")
        print(f"   - Columns: {list(df.columns)[:5]}...")
        
        # Create basic session structure
        emergency_session = {
            "metadata": {
                "id": file_id,
                "original_name": original_name,
                "size": file_size,
                "mime_type": "text/csv",
                "upload_timestamp": datetime.now().isoformat(),
                "temp_path": csv_file_path,
                "status": "schema_confirmed"  # Skip ahead to allow profiling
            },
            "encoding": "utf-8",
            "delimiter": ",",
            "preview_data": {
                "preview_rows": df.head().values.tolist(),
                "total_rows": len(df),
                "delimiter": ",",
                "encoding": "utf-8"
            },
            "header_analysis": {
                "has_headers": True,
                "confidence": 95,
                "reasoning": "Emergency session - assuming headers present"
            },
            "header_config": {
                "has_headers": True,
                "header_row": 0,
                "skip_rows": 0
            },
            "final_schema": {
                "columns": [
                    {
                        "name": col,
                        "data_type": "string",  # Default to string for safety
                        "confidence_score": 70,
                        "sample_values": df[col].dropna().head(3).tolist(),
                        "nullable": True,
                        "unique": False,
                        "description": None
                    }
                    for col in df.columns
                ],
                "row_count": len(df),
                "has_header": True,
                "encoding": "utf-8",
                "delimiter": ","
            }
        }
        
        # Save emergency session
        session_dir = "../temp/sessions"
        os.makedirs(session_dir, exist_ok=True)
        
        session_file = os.path.join(session_dir, f"{file_id}.json")
        with open(session_file, 'w') as f:
            json.dump(emergency_session, f, indent=2)
        
        print(f"✅ Emergency session created: {session_file}")
        print(f"🎯 You can now try profiling with file_id: {file_id}")
        
        return file_id
        
    except Exception as e:
        print(f"❌ Failed to create emergency session: {e}")
        return None

def main():
    print("🚨 SESSION RECOVERY SCRIPT")
    print("=" * 40)
    
    # Find recent CSV files
    csv_files = find_recent_csv_files()
    
    if not csv_files:
        print("❌ No CSV files found in temp directory")
        return
    
    # Use the most recent file
    latest_csv = csv_files[0]
    print(f"\n🎯 Using most recent file: {os.path.basename(latest_csv)}")
    
    # Create emergency session
    file_id = create_emergency_session(latest_csv)
    
    if file_id:
        print(f"\n🎉 SUCCESS!")
        print(f"📋 Emergency session created for file_id: {file_id}")
        print(f"🚀 You can now try data profiling in the UI")
        print(f"💡 Or test directly: POST /api/start-profiling/{file_id}")
    else:
        print(f"\n❌ Failed to create emergency session")

if __name__ == "__main__":
    main()