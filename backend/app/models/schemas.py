# app/models/schemas.py
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime

class DataType(str, Enum):
    STRING = "string"
    WHOLE_NUMBER = "whole_number"  # FIXED: Added user-friendly whole number type
    IDENTIFIER = "identifier"  # New type for IDs, codes, etc.
    INTEGER = "integer"  # Keep for backward compatibility
    FLOAT = "float"
    DATE = "date"
    DATETIME = "datetime"
    BOOLEAN = "boolean"
    EMAIL = "email"
    PHONE = "phone"
    CURRENCY = "currency"
    URL = "url"
    JSON = "json"
    CUSTOM = "custom"

class ColumnSchema(BaseModel):
    name: str
    data_type: DataType
    confidence_score: float = Field(ge=0, le=100)
    sample_values: List[Any] = []
    nullable: bool = True
    unique: bool = False
    description: Optional[str] = None

class TableSchema(BaseModel):
    columns: List[ColumnSchema]
    row_count: int
    has_header: bool
    encoding: str
    delimiter: str

class HeaderConfig(BaseModel):
    has_headers: bool
    header_row: int = 0
    skip_rows: int = 0

class UserColumnEdit(BaseModel):
    name: str
    data_type: DataType
    description: Optional[str] = None

class UserSchema(BaseModel):
    columns: List[UserColumnEdit]

class ValidationResult(BaseModel):
    valid: bool
    confidence: float
    warnings: List[str] = []

class PreviewData(BaseModel):
    preview_rows: List[List[str]]
    total_rows: int
    delimiter: str
    encoding: str

# FIXED: File metadata class that matches main.py usage
class FileMetadata(BaseModel):
    """File metadata for uploads"""
    id: str
    original_name: str  # FIXED: main.py uses original_name
    size: int
    mime_type: Optional[str] = None  # FIXED: main.py uses mime_type
    upload_timestamp: datetime = Field(default_factory=datetime.now)
    temp_path: str  # FIXED: main.py uses temp_path
    status: str = "uploaded"

# File upload and processing models
class FileData(BaseModel):
    file_id: str
    filename: str
    size: int
    preview: List[List[str]]
    detected_header: bool
    header_confidence: float
    encoding: str
    delimiter: str

# Keep 'schema' field name to match main.py usage (no Pydantic conflict in responses)
class HeaderConfirmResponse(BaseModel):
    schema: TableSchema
    column_count: int
    row_count: int

class SchemaFinalizeResponse(BaseModel):
    status: str
    message: str
    schema: TableSchema
    next_step: str

# Type inference models that are imported by main.py
class TypeInference(BaseModel):
    """Type inference result for a column"""
    column_name: str
    suggested_type: DataType
    confidence: float = Field(ge=0, le=100)
    reasoning: str
    sample_values: List[Any] = []

class InferenceRequest(BaseModel):
    """Request for type inference"""
    file_id: str
    column_names: List[str]
    sample_size: int = 1000

class InferenceResponse(BaseModel):
    """Response from type inference"""
    file_id: str
    inferences: List[TypeInference]
    processing_time: float

# API Response models
class APIResponse(BaseModel):
    """Standard API response wrapper"""
    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None

# File processing status
class ProcessingStatus(str, Enum):
    UPLOADED = "uploaded"
    ANALYZING = "analyzing"
    PROCESSED = "processed"
    ERROR = "error"

class FileStatus(BaseModel):
    """File processing status"""
    file_id: str
    status: ProcessingStatus
    progress: float = Field(ge=0, le=100)
    message: Optional[str] = None
    error: Optional[str] = None