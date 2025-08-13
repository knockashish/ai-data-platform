from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.services.data_profiling_service import DataProfilingService
from app.models.step2_schemas import (
    DataProfile, ProfilingOptions, ProfilingProgress, ProfilingStage,
    ProfilingStatusResponse, ProfileSummaryResponse, ColumnProfileResponse,
    QualityDashboardData, ProfilingJobStatus
)
import pandas as pd
import numpy as np
import os
import uuid
import aiofiles
import chardet
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import asyncio
from dotenv import load_dotenv
import json
import os
from datetime import datetime
from typing import Dict, Any

# Load environment variables
load_dotenv()

# Import our custom modules
from app.services.file_service import FileService
from app.services.ai_service import AIService
from app.models.schemas import (
    FileMetadata, TableSchema, ColumnSchema, HeaderConfig, 
    UserSchema, TypeInference, DataType
)

# Initialize FastAPI app
app = FastAPI(
    title="AI Data Platform",
    description="AI-powered data ingestion and transformation platform",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
file_service = FileService()
ai_service = AIService()
profiling_service = DataProfilingService()

# Store for file sessions (in production, use Redis or database)
file_sessions = {}

# Store for profiling jobs (in production, use Redis or database)
profiling_jobs: Dict[str, ProfilingJobStatus] = {}
profiling_progress: Dict[str, List[ProfilingProgress]] = {}

@app.get("/")
async def root():
    return {"message": "AI Data Platform API", "status": "running"}

@app.post("/api/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    """
    Upload and initially process a CSV file
    """
    try:
        # Validate file
        if not file.filename.lower().endswith('.csv'):
            raise HTTPException(status_code=400, detail="Only CSV files are allowed")
        
        # Check file size
        max_size = int(os.getenv("MAX_FILE_SIZE", 104857600))  # 100MB default
        file_content = await file.read()
        if len(file_content) > max_size:
            raise HTTPException(status_code=400, detail=f"File too large. Max size: {max_size/1024/1024:.1f}MB")
        
        # Generate file ID and metadata
        file_id = str(uuid.uuid4())
        file_metadata = FileMetadata(
            id=file_id,
            original_name=file.filename,
            size=len(file_content),
            mime_type=file.content_type,
            upload_timestamp=datetime.now(),
            temp_path=f"../temp/{file_id}.csv",
            status="uploaded"
        )
        
        # Save file temporarily
        temp_path = file_metadata.temp_path
        os.makedirs(os.path.dirname(temp_path), exist_ok=True)
        
        async with aiofiles.open(temp_path, 'wb') as f:
            await f.write(file_content)
        
        # Detect encoding
        encoding = chardet.detect(file_content)['encoding'] or 'utf-8'
        
        # Initial file analysis
        preview_data = await file_service.analyze_csv_preview(temp_path, encoding)
        
        # AI-powered header detection
        header_analysis = await ai_service.detect_headers(preview_data['preview_rows'])
        
        # Store session data
        file_sessions[file_id] = {
            'metadata': file_metadata,
            'encoding': encoding,
            'delimiter': preview_data['delimiter'],
            'preview_data': preview_data,
            'header_analysis': header_analysis
        }
        
        return {
            "file_id": file_id,
            "filename": file.filename,
            "size": len(file_content),
            "preview": preview_data['preview_rows'][:10],  # First 10 rows
            "detected_header": header_analysis['has_headers'],
            "header_confidence": header_analysis['confidence'],
            "encoding": encoding,
            "delimiter": preview_data['delimiter']
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

@app.post("/api/confirm-headers/{file_id}")
async def confirm_headers(file_id: str, header_config: HeaderConfig):
    """
    Confirm header configuration and perform type inference
    """
    try:
        if file_id not in file_sessions:
            raise HTTPException(status_code=404, detail="File session not found")
        
        session = file_sessions[file_id]
        
        # Extract column names based on header configuration
        column_names = await file_service.extract_column_names(
            session['metadata'].temp_path,
            session['encoding'],
            session['delimiter'],
            header_config
        )
        
        # Load data sample for type inference
        df_sample = await file_service.load_data_sample(
            session['metadata'].temp_path,
            session['encoding'],
            session['delimiter'],
            header_config,
            sample_size=1000
        )
        
        # Perform AI-powered type inference
        type_inferences = await ai_service.infer_data_types(column_names, df_sample)
        
        # Create table schema
        columns = []
        for col_name, inference in type_inferences.items():
            column_schema = ColumnSchema(
                name=col_name,
                data_type=inference['data_type'],
                confidence_score=inference['confidence'],
                sample_values=df_sample[col_name].dropna().head(5).tolist(),
                nullable=df_sample[col_name].isnull().any(),
                unique=df_sample[col_name].nunique() == len(df_sample[col_name])
            )
            columns.append(column_schema)
        
        table_schema = TableSchema(
            columns=columns,
            row_count=len(df_sample),
            has_header=header_config.has_headers,
            encoding=session['encoding'],
            delimiter=session['delimiter']
        )
        
        # Update session
        session['table_schema'] = table_schema
        session['header_config'] = header_config
        
        return {
            "schema": table_schema.dict(),
            "column_count": len(columns),
            "row_count": table_schema.row_count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Header confirmation failed: {str(e)}")

@app.post("/api/finalize-schema/{file_id}")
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
        raise HTTPException(status_code=500, detail=f"Schema finalization failed: {str(e)}")

@app.get("/api/file-status/{file_id}")
async def get_file_status(file_id: str):
    """
    Get current status of a file processing session
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File session not found")
    
    session = file_sessions[file_id]
    return {
        "file_id": file_id,
        "status": session['metadata'].status,
        "filename": session['metadata'].original_name,
        "upload_time": session['metadata'].upload_timestamp,
        "has_schema": 'final_schema' in session
    }

@app.delete("/api/cleanup/{file_id}")
async def cleanup_file(file_id: str):
    """
    Clean up temporary files and session data
    """
    try:
        if file_id in file_sessions:
            session = file_sessions[file_id]
            temp_path = session['metadata'].temp_path
            
            # Delete temporary file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            # Remove from sessions
            del file_sessions[file_id]
        
        return {"status": "success", "message": "Cleanup completed"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cleanup failed: {str(e)}")

@app.post("/api/start-profiling/{file_id}")
async def start_data_profiling(file_id: str, options: ProfilingOptions = ProfilingOptions()):
    """
    Start data profiling process
    """
    try:
        print(f"🔍 DEBUG: Starting profiling for file_id: {file_id}")
        
        if file_id not in file_sessions:
            print(f"❌ DEBUG: File session not found for {file_id}")
            raise HTTPException(status_code=404, detail="File session not found")
        
        session = file_sessions[file_id]
        print(f"✅ DEBUG: Found session for {file_id}")
        
        # Check if schema is confirmed
        if 'final_schema' not in session:
            print(f"❌ DEBUG: No final_schema in session")
            raise HTTPException(status_code=400, detail="Schema must be confirmed before profiling")
        
        print(f"✅ DEBUG: Schema confirmed, proceeding with profiling")
        
        # Generate job ID
        job_id = str(uuid.uuid4())
        print(f"🆔 DEBUG: Generated job_id: {job_id}")
        
        # Initialize job status
        profiling_jobs[job_id] = ProfilingJobStatus(
            job_id=job_id,
            status="running",
            progress_stages=[],
            started_at=datetime.now()
        )
        
        profiling_progress[job_id] = []
        print(f"📈 DEBUG: Initialized job status and progress tracking")
        
        # Set up progress callback (nested function)
        async def progress_callback(stage: str, completed: bool, message: str = ""):
            print(f"📊 MAIN PROGRESS: {stage} - {'✅ Completed' if completed else '⏳ In Progress'} - {message}")
            try:
                progress = ProfilingProgress(
                    stage=ProfilingStage(stage),
                    completed=completed,
                    message=message
                )
                profiling_progress[job_id].append(progress)
                profiling_jobs[job_id].progress_stages = profiling_progress[job_id]
                print(f"📈 Progress stored. Total stages: {len(profiling_progress[job_id])}")
            except Exception as e:
                print(f"❌ Progress callback error: {str(e)}")
                import traceback
                traceback.print_exc()
        
        profiling_service.set_progress_callback(progress_callback)
        print(f"🔧 DEBUG: Progress callback set")
        
        # Start profiling in background
        asyncio.create_task(run_profiling_job(job_id, file_id, session, options))
        print(f"🚀 DEBUG: Background task started")
        
        return {
            "job_id": job_id,
            "status": "started",
            "message": "Data profiling started"
        }
        
    except Exception as e:
        print(f"💥 DEBUG: Error in start_data_profiling: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to start profiling: {str(e)}")

async def run_profiling_job(job_id: str, file_id: str, session: dict, options: ProfilingOptions):
    """
    Background task to run data profiling with enhanced debugging
    """
    try:
        print(f"🚀 DEBUG: Starting profiling job {job_id} for file {file_id}")
        print(f"📁 DEBUG: File path: {session['metadata'].temp_path}")
        print(f"🔤 DEBUG: Encoding: {session['encoding']}")
        print(f"🔗 DEBUG: Delimiter: {session['delimiter']}")
        print(f"📋 DEBUG: Schema columns: {[col.name for col in session['final_schema'].columns]}")
        
        # Check if file exists
        if not os.path.exists(session['metadata'].temp_path):
            raise Exception(f"File not found: {session['metadata'].temp_path}")
        
        print(f"✅ DEBUG: File exists, starting profiling service")
        
        # Run the profiling
        data_profile = await profiling_service.profile_dataset(
            file_id=file_id,
            file_path=session['metadata'].temp_path,
            encoding=session['encoding'],
            delimiter=session['delimiter'],
            schema=session['final_schema']
        )
        
        print(f"✅ DEBUG: Profiling completed for job {job_id}")
        print(f"📊 DEBUG: Profile overview:")
        print(f"   - Total rows: {data_profile.total_rows:,}")
        print(f"   - Total columns: {data_profile.total_columns}")
        print(f"   - Overall quality: {data_profile.overall_quality_score:.1f}%")
        print(f"   - Column profiles: {len(data_profile.column_profiles)}")
        print(f"   - Quality issues: {len(data_profile.quality_issues)}")
        print(f"   - Processing time: {data_profile.processing_time_seconds:.2f}s")
        
        # Update job status
        profiling_jobs[job_id].status = "completed"
        profiling_jobs[job_id].result = data_profile
        profiling_jobs[job_id].completed_at = datetime.now()
        
        # Store the profile in session
        session['data_profile'] = data_profile
        
        print(f"✅ DEBUG: Job {job_id} marked as completed and stored in session")
        
    except Exception as e:
        print(f"💥 DEBUG: Error in profiling job {job_id}: {str(e)}")
        print(f"🔍 DEBUG: Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        
        # Update job status with error
        profiling_jobs[job_id].status = "failed"
        profiling_jobs[job_id].error_message = str(e)
        profiling_jobs[job_id].completed_at = datetime.now()

@app.get("/api/profiling-status/{job_id}")
async def get_profiling_status(job_id: str):
    """
    Get profiling job status and progress with enhanced debugging
    """
    print(f"🔍 DEBUG: Checking status for job_id: {job_id}")
    
    if job_id not in profiling_jobs:
        print(f"❌ DEBUG: Job not found. Available jobs: {list(profiling_jobs.keys())}")
        raise HTTPException(status_code=404, detail="Profiling job not found")
    
    job = profiling_jobs[job_id]
    progress_list = profiling_progress.get(job_id, [])
    
    print(f"📊 DEBUG: Job status: {job.status}")
    print(f"📈 DEBUG: Progress stages: {len(progress_list)}")
    
    # Calculate completion percentage correctly
    if job.status == "completed":
        completion_percentage = 100.0
        current_stage = None
    elif job.status == "failed":
        completion_percentage = 0.0
        current_stage = ProfilingStage.ERROR
    else:
        # Count completed stages
        completed_stages = sum(1 for p in progress_list if p.completed and p.stage != ProfilingStage.ERROR)
        total_stages = 9  # Total number of profiling stages
        completion_percentage = (completed_stages / total_stages) * 100
        
        # Get current stage (last incomplete stage)
        current_stage = None
        if progress_list:
            latest_progress = progress_list[-1]
            if not latest_progress.completed:
                current_stage = latest_progress.stage
    
    print(f"📊 DEBUG: Completion: {completion_percentage:.1f}%")
    print(f"📌 DEBUG: Current stage: {current_stage}")
    
    response = ProfilingStatusResponse(
        status=job.status,
        progress=progress_list,
        current_stage=current_stage,
        completion_percentage=completion_percentage,
        estimated_time_remaining=None
    )
    
    print(f"📤 DEBUG: Returning status response")
    return response

@app.get("/api/data-profile/{file_id}")
async def get_data_profile(file_id: str):
    """
    Get complete data profile results
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File session not found")
    
    session = file_sessions[file_id]
    
    if 'data_profile' not in session:
        raise HTTPException(status_code=404, detail="Data profile not found. Run profiling first.")
    
    return session['data_profile']

@app.get("/api/profile-summary/{file_id}")
async def get_profile_summary(file_id: str):
    """
    Get summary of data profile
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File session not found")
    
    session = file_sessions[file_id]
    
    if 'data_profile' not in session:
        raise HTTPException(status_code=404, detail="Data profile not found. Run profiling first.")
    
    profile: DataProfile = session['data_profile']
    
    high_severity_issues = sum(1 for issue in profile.quality_issues if issue.severity == "high")
    
    return ProfileSummaryResponse(
        file_id=file_id,
        overall_quality_score=profile.overall_quality_score,
        total_rows=profile.total_rows,
        total_columns=profile.total_columns,
        issues_count=len(profile.quality_issues),
        high_severity_issues=high_severity_issues,
        processing_time_seconds=profile.processing_time_seconds
    )

@app.get("/api/column-profile/{file_id}/{column_name}")
async def get_column_profile(file_id: str, column_name: str):
    """
    Get detailed profile for specific column
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File session not found")
    
    session = file_sessions[file_id]
    
    if 'data_profile' not in session:
        raise HTTPException(status_code=404, detail="Data profile not found. Run profiling first.")
    
    profile: DataProfile = session['data_profile']
    
    # Find column profile
    column_profile = None
    for col_profile in profile.column_profiles:
        if col_profile.column_name == column_name:
            column_profile = col_profile
            break
    
    if not column_profile:
        raise HTTPException(status_code=404, detail=f"Column '{column_name}' not found")
    
    # Find related issues
    related_issues = [
        issue for issue in profile.quality_issues 
        if issue.column_name == column_name
    ]
    
    # Generate recommendations
    recommendations = []
    if column_profile.completeness_score < 90:
        recommendations.append("Consider implementing data validation at source to reduce missing values")
    if column_profile.validity_score < 95:
        recommendations.append("Add format validation rules to ensure data consistency")
    if len(column_profile.outliers) > 0:
        recommendations.append("Review outlier values for potential data entry errors")
    if column_profile.uniqueness_score < 100 and column_profile.data_type in ["email", "phone"]:
        recommendations.append("Implement duplicate detection and removal process")
    
    return ColumnProfileResponse(
        column_profile=column_profile,
        related_issues=related_issues,
        recommendations=recommendations
    )

@app.get("/api/quality-dashboard/{file_id}")
async def get_quality_dashboard_data(file_id: str):
    """
    Get data for quality dashboard
    """
    if file_id not in file_sessions:
        raise HTTPException(status_code=404, detail="File session not found")
    
    session = file_sessions[file_id]
    
    if 'data_profile' not in session:
        raise HTTPException(status_code=404, detail="Data profile not found. Run profiling first.")
    
    profile: DataProfile = session['data_profile']
    
    # Overall scores
    overall_scores = {
        "overall": profile.overall_quality_score,
        "completeness": profile.completeness_score,
        "validity": profile.validity_score,
        "consistency": profile.consistency_score,
        "accuracy": profile.accuracy_score
    }
    
    # Column summary
    column_summary = []
    for col_profile in profile.column_profiles:
        col_issues = [issue for issue in profile.quality_issues if issue.column_name == col_profile.column_name]
        
        column_summary.append({
            "column_name": col_profile.column_name,
            "data_type": col_profile.data_type,
            "completeness": col_profile.completeness_score,
            "validity": col_profile.validity_score,
            "issues_count": len(col_issues),
            "has_outliers": len(col_profile.outliers) > 0,
            "null_percentage": (col_profile.null_count / col_profile.total_count) * 100 if col_profile.total_count > 0 else 0
        })
    
    # Top issues (sorted by severity and affected rows)
    severity_order = {"critical": 4, "high": 3, "medium": 2, "low": 1}
    top_issues = sorted(
        profile.quality_issues,
        key=lambda x: (severity_order.get(x.severity, 0), x.affected_rows),
        reverse=True
    )[:10]  # Top 10 issues
    
    return QualityDashboardData(
        overall_scores=overall_scores,
        column_summary=column_summary,
        top_issues=top_issues
    )

@app.delete("/api/profiling-cleanup/{job_id}")
async def cleanup_profiling_job(job_id: str):
    """
    Clean up profiling job data
    """
    try:
        if job_id in profiling_jobs:
            del profiling_jobs[job_id]
        if job_id in profiling_progress:
            del profiling_progress[job_id]
        
        return {"status": "success", "message": "Profiling job cleaned up"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cleanup failed: {str(e)}")

@app.get("/api/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_sessions": len(file_sessions),
        "active_profiling_jobs": len(profiling_jobs),
        "ai_service_available": await ai_service.test_connection()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app, 
        host=os.getenv("HOST", "localhost"), 
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )