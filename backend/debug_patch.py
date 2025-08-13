import re

# Read the main.py file
with open('app/main.py', 'r') as f:
    content = f.read()

# Add debug logging to finalize_schema function
debug_code = '''@app.post("/api/finalize-schema/{file_id}")
async def finalize_schema(file_id: str, user_schema: UserSchema):
    """
    Finalize the schema with user modifications
    """
    try:
        if file_id not in file_sessions:
            raise HTTPException(status_code=404, detail="File session not found")
        
        session = file_sessions[file_id]
        
        # Debug logging
        print(f"DEBUG: User schema has {len(user_schema.columns)} columns")
        print(f"DEBUG: User schema columns: {[col.name for col in user_schema.columns]}")
        
        # Check what's in the session
        if 'table_schema' in session:
            original_schema = session['table_schema']
            print(f"DEBUG: Original schema has {len(original_schema.columns)} columns")
            print(f"DEBUG: Original columns: {[col.name for col in original_schema.columns]}")
        
        # Validate user schema
        validated_schema = await file_service.validate_user_schema(
            session['metadata'].temp_path,
            session['encoding'],
            session['delimiter'],
            session['header_config'],
            user_schema
        )
        
        # Store final schema
        session['final_schema'] = validated_schema
        session['metadata'].status = "schema_confirmed"
        
        return {
            "status": "success",
            "message": "Schema confirmed successfully",
            "schema": validated_schema.dict(),
            "next_step": "data_profiling"
        }
        
    except Exception as e:
        print(f"DEBUG: Error in finalize_schema: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Schema finalization failed: {str(e)}")'''

# Replace the finalize_schema function
pattern = r'@app\.post\("/api/finalize-schema/\{file_id\}"\).*?raise HTTPException\(status_code=500, detail=f"Schema finalization failed: \{str\(e\)\}"\)'
content = re.sub(pattern, debug_code, content, flags=re.DOTALL)

# Write back
with open('app/main.py', 'w') as f:
    f.write(content)

print("Debug logging added to main.py")
