from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

from app.models.schemas import DataType

class QualityIssueType(str, Enum):
    MISSING_VALUES = "missing_values"
    INVALID_FORMAT = "invalid_format"
    OUTLIERS = "outliers"
    DUPLICATES = "duplicates"
    INCONSISTENT_FORMAT = "inconsistent_format"
    OUT_OF_RANGE = "out_of_range"
    REFERENTIAL_INTEGRITY = "referential_integrity"

class QualityIssueSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ProfilingStage(str, Enum):
    LOADING = "loading"
    BASIC_STATS = "basic_stats"
    QUALITY_ASSESSMENT = "quality_assessment"
    PATTERN_ANALYSIS = "pattern_analysis"
    COLUMN_PROFILING = "column_profiling"
    CORRELATION_ANALYSIS = "correlation_analysis"
    ISSUE_DETECTION = "issue_detection"
    QUALITY_SCORING = "quality_scoring"
    FINALIZING = "finalizing"
    ERROR = "error"

class ProfilingProgress(BaseModel):
    stage: ProfilingStage
    completed: bool
    message: str = ""
    timestamp: datetime = Field(default_factory=datetime.now)

class ColumnProfile(BaseModel):
    column_name: str
    data_type: DataType
    total_count: int
    null_count: int
    unique_count: int
    duplicate_count: int
    
    # Statistical measures
    min_value: Optional[Any] = None
    max_value: Optional[Any] = None
    mean_value: Optional[float] = None
    median_value: Optional[float] = None
    mode_value: Optional[Any] = None
    std_deviation: Optional[float] = None
    
    # Percentiles
    percentile_25: Optional[float] = None
    percentile_50: Optional[float] = None
    percentile_75: Optional[float] = None
    percentile_95: Optional[float] = None
    
    # Quality metrics
    completeness_score: float
    validity_score: float
    uniqueness_score: float
    consistency_score: Optional[float] = None
    
    # Patterns and anomalies
    common_patterns: List[str] = []
    outliers: List[Any] = []
    sample_values: List[Any] = []
    
    # Distribution
    value_distribution: Dict[str, int] = {}
    histogram_data: Optional[Dict[str, Any]] = None
    
    class Config:
        use_enum_values = True

class QualityIssue(BaseModel):
    issue_type: QualityIssueType
    severity: QualityIssueSeverity
    column_name: Optional[str] = None
    description: str
    affected_rows: int
    suggested_action: str
    auto_fixable: bool = False
    
    class Config:
        use_enum_values = True

class DataProfile(BaseModel):
    file_id: str
    schema_id: str
    total_rows: int
    total_columns: int
    
    # Overall quality scores
    overall_quality_score: float
    completeness_score: float
    validity_score: float
    consistency_score: float
    accuracy_score: float
    
    # Column profiles
    column_profiles: List[ColumnProfile]
    
    # Cross-column analysis
    correlations: Dict[str, Dict[str, float]] = {}
    
    # Quality issues
    quality_issues: List[QualityIssue] = []
    
    # Metadata
    profiling_timestamp: datetime = Field(default_factory=datetime.now)
    processing_time_seconds: float
    
    class Config:
        use_enum_values = True

class ProfilingOptions(BaseModel):
    include_correlations: bool = True
    include_patterns: bool = True
    include_outliers: bool = True
    sample_size: Optional[int] = None
    histogram_bins: int = 20

# Response models for API
class ProfilingStatusResponse(BaseModel):
    status: str
    progress: List[ProfilingProgress]
    current_stage: Optional[ProfilingStage] = None
    completion_percentage: float
    estimated_time_remaining: Optional[float] = None

class ProfileSummaryResponse(BaseModel):
    file_id: str
    overall_quality_score: float
    total_rows: int
    total_columns: int
    issues_count: int
    high_severity_issues: int
    processing_time_seconds: float
    
class ColumnProfileResponse(BaseModel):
    column_profile: ColumnProfile
    related_issues: List[QualityIssue]
    recommendations: List[str] = []

class QualityDashboardData(BaseModel):
    overall_scores: Dict[str, float]
    column_summary: List[Dict[str, Any]]
    top_issues: List[QualityIssue]
    quality_trends: Optional[Dict[str, Any]] = None

class ProfilingJobStatus(BaseModel):
    job_id: str
    status: str  # "running", "completed", "failed"
    progress_stages: List[ProfilingProgress]
    result: Optional[DataProfile] = None
    error_message: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None