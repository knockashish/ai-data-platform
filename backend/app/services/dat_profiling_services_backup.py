# app/services/data_profiling_service.py
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import asyncio
from datetime import datetime
import json
from scipy import stats
from collections import Counter

from app.models.schemas import TableSchema, DataType
from app.models.step2_schemas import (
    DataProfile, ColumnProfile, QualityIssue, ProfilingProgress,
    QualityIssueType, QualityIssueSeverity
)

class DataProfilingService:
    def __init__(self):
        self.progress_callback = None
        
    def set_progress_callback(self, callback):
        """Set callback function to report progress"""
        self.progress_callback = callback
    
    async def update_progress(self, stage: str, completed: bool, message: str = ""):
        """Update progress and notify UI"""
        print(f"📊 PROGRESS UPDATE: {stage} - {'✅ Completed' if completed else '⏳ In Progress'} - {message}")
        
        if self.progress_callback:
            try:
                await self.progress_callback(stage, completed, message)
                print(f"✅ Progress callback executed successfully for {stage}")
            except Exception as e:
                print(f"❌ Progress callback failed: {str(e)}")
        else:
            print(f"⚠️ No progress callback set!")
        
        # Small delay to make progress visible
        await asyncio.sleep(0.1)
    
    async def profile_dataset(
        self, 
        file_id: str, 
        file_path: str,
        encoding: str,
        delimiter: str,
        schema: TableSchema
    ) -> DataProfile:
        """
        Generate comprehensive data profile with progress tracking
        """
        start_time = datetime.now()
        
        try:
            # Stage 1: Load Dataset
            await self.update_progress("loading", False, "Loading dataset...")
            df = await self._load_full_dataset(file_path, encoding, delimiter, schema)
            await self.update_progress("loading", True, f"Loaded {len(df):,} rows")
            
            # CRITICAL FIX: Verify column alignment
            await self.update_progress("loading", False, "Verifying column alignment...")
            df = await self._verify_column_alignment(df, schema)
            await self.update_progress("loading", True, f"Column alignment verified - {len(df.columns)} columns")
            
            # Stage 2: Basic Statistics
            await self.update_progress("basic_stats", False, "Computing basic statistics...")
            basic_stats = await self._compute_basic_statistics(df)
            await self.update_progress("basic_stats", True, f"Analyzed {len(df.columns)} columns")
            
            # Stage 3: Data Quality Assessment
            await self.update_progress("quality_assessment", False, "Assessing data quality...")
            quality_metrics = await self._assess_data_quality(df, schema)
            await self.update_progress("quality_assessment", True, "Quality assessment completed")
            
            # Stage 4: Pattern Analysis
            await self.update_progress("pattern_analysis", False, "Analyzing data patterns...")
            patterns = await self._analyze_patterns(df, schema)
            await self.update_progress("pattern_analysis", True, "Pattern analysis completed")
            
            # Stage 5: Generate Column Profiles
            await self.update_progress("column_profiling", False, "Creating detailed column profiles...")
            column_profiles = await self._generate_column_profiles(df, schema, basic_stats, quality_metrics, patterns)
            await self.update_progress("column_profiling", True, f"Profiled {len(column_profiles)} columns")
            
            # Stage 6: Cross-Column Analysis
            await self.update_progress("correlation_analysis", False, "Analyzing column relationships...")
            correlations = await self._compute_correlations(df)
            await self.update_progress("correlation_analysis", True, "Correlation analysis completed")
            
            # Stage 7: Quality Issues Detection
            await self.update_progress("issue_detection", False, "Detecting quality issues...")
            quality_issues = await self._detect_quality_issues(df, schema, column_profiles)
            await self.update_progress("issue_detection", True, f"Found {len(quality_issues)} quality issues")
            
            # Stage 8: Overall Quality Scoring
            await self.update_progress("quality_scoring", False, "Computing overall quality scores...")
            overall_scores = await self._compute_overall_quality_scores(column_profiles, quality_issues)
            await self.update_progress("quality_scoring", True, f"Overall quality score: {overall_scores['overall']:.0f}%")
            
            # Stage 9: Finalize Profile
            await self.update_progress("finalizing", False, "Finalizing data profile...")
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            data_profile = DataProfile(
                file_id=file_id,
                schema_id=getattr(schema, 'id', 'unknown'),
                total_rows=len(df),
                total_columns=len(df.columns),
                overall_quality_score=overall_scores['overall'],
                completeness_score=overall_scores['completeness'],
                validity_score=overall_scores['validity'],
                consistency_score=overall_scores['consistency'],
                accuracy_score=overall_scores['accuracy'],
                column_profiles=column_profiles,
                correlations=correlations,
                quality_issues=quality_issues,
                processing_time_seconds=processing_time
            )
            
            await self.update_progress("finalizing", True, "Data profiling completed!")
            
            return data_profile
            
        except Exception as e:
            await self.update_progress("error", True, f"Error: {str(e)}")
            raise Exception(f"Profiling failed: {str(e)}")
    
    async def _verify_column_alignment(self, df: pd.DataFrame, schema: TableSchema) -> pd.DataFrame:
        """
        CRITICAL FIX: Verify that DataFrame columns match schema columns exactly
        """
        try:
            schema_column_names = [col.name for col in schema.columns]
            df_column_names = list(df.columns)
            
            print(f"📋 Schema expects {len(schema_column_names)} columns: {schema_column_names[:5]}...")
            print(f"📋 DataFrame has {len(df_column_names)} columns: {df_column_names[:5]}...")
            
            # Check if lengths match
            if len(schema_column_names) != len(df_column_names):
                print(f"⚠️ Column count mismatch: Schema={len(schema_column_names)}, DataFrame={len(df_column_names)}")
                
                # Adjust DataFrame to match schema length
                if len(df_column_names) > len(schema_column_names):
                    # Too many columns in DataFrame - truncate
                    df = df.iloc[:, :len(schema_column_names)]
                    print(f"🔧 Truncated DataFrame to {len(schema_column_names)} columns")
                else:
                    # Too few columns in DataFrame - add empty columns
                    for i in range(len(df_column_names), len(schema_column_names)):
                        df[f'missing_col_{i}'] = ''
                    print(f"🔧 Added {len(schema_column_names) - len(df_column_names)} empty columns")
            
            # Rename DataFrame columns to match schema
            df.columns = schema_column_names
            print(f"✅ Column alignment fixed - DataFrame now has columns: {list(df.columns)[:5]}...")
            
            return df
            
        except Exception as e:
            print(f"❌ Error in column alignment: {str(e)}")
            raise Exception(f"Failed to align columns: {str(e)}")
    
    async def _load_full_dataset(self, file_path: str, encoding: str, delimiter: str, schema: TableSchema) -> pd.DataFrame:
        """Load the complete dataset with proper data types"""
        try:
            # Build dtype mapping from schema
            dtype_mapping = {}
            parse_dates = []
            
            for col_schema in schema.columns:
                col_name = col_schema.name
                # FIXED: Handle integer/whole number types properly
                if col_schema.data_type in [DataType.INTEGER, 'whole_number']:
                    dtype_mapping[col_name] = 'Int64'  # Nullable integer
                elif col_schema.data_type == DataType.FLOAT:
                    dtype_mapping[col_name] = 'float64'
                elif col_schema.data_type in [DataType.DATE, DataType.DATETIME]:
                    parse_dates.append(col_name)
                else:
                    dtype_mapping[col_name] = 'string'
            
            # Read CSV with proper types
            df = pd.read_csv(
                file_path,
                encoding=encoding,
                delimiter=delimiter,
                header=0 if schema.has_header else None,
                dtype=dtype_mapping,
                parse_dates=parse_dates,
                keep_default_na=True,
                na_values=['', 'NULL', 'null', 'N/A', 'n/a', 'NA', 'na']
            )
            
            # Set column names if no header
            if not schema.has_header:
                df.columns = [col.name for col in schema.columns]
            
            print(f"📊 Loaded dataset: {len(df)} rows × {len(df.columns)} columns")
            return df
            
        except Exception as e:
            raise Exception(f"Failed to load dataset: {str(e)}")
    
    async def _compute_basic_statistics(self, df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Compute basic statistics for all columns"""
        stats = {}
        
        for column in df.columns:
            col_stats = {
                'total_count': len(df),
                'null_count': df[column].isnull().sum(),
                'unique_count': df[column].nunique(),
                'duplicate_count': len(df) - df[column].nunique() if not df[column].isnull().all() else 0
            }
            
            # Add type-specific statistics
            if df[column].dtype in ['int64', 'Int64', 'float64']:
                non_null_series = df[column].dropna()
                if len(non_null_series) > 0:
                    col_stats.update({
                        'min_value': float(non_null_series.min()),
                        'max_value': float(non_null_series.max()),
                        'mean_value': float(non_null_series.mean()),
                        'median_value': float(non_null_series.median()),
                        'std_deviation': float(non_null_series.std()) if len(non_null_series) > 1 else 0.0,
                        'percentile_25': float(non_null_series.quantile(0.25)),
                        'percentile_50': float(non_null_series.quantile(0.50)),
                        'percentile_75': float(non_null_series.quantile(0.75)),
                        'percentile_95': float(non_null_series.quantile(0.95))
                    })
            
            # Value distribution (top 10 most common values) - ensure string keys
            value_counts = df[column].value_counts().head(10)
            col_stats['value_distribution'] = {str(k): v for k, v in value_counts.to_dict().items()}
            
            # Sample values (ensure they're JSON serializable)
            sample_values = df[column].dropna().head(10).tolist()
            col_stats['sample_values'] = [str(val) if not pd.isna(val) else None for val in sample_values]
            
            stats[column] = col_stats
        
        return stats
    
    async def _assess_data_quality(self, df: pd.DataFrame, schema: TableSchema) -> Dict[str, Dict[str, float]]:
        """
        Assess data quality metrics with detailed calculations and explanations
        """
        quality_metrics = {}
        
        for col_schema in schema.columns:
            col_name = col_schema.name
            if col_name not in df.columns:
                continue
                
            col_series = df[col_name]
            
            # 1. COMPLETENESS SCORE
            # Formula: (Non-null values / Total values) × 100%
            total_count = len(df)
            null_count = col_series.isnull().sum()
            non_null_count = total_count - null_count
            completeness = (non_null_count / total_count) * 100 if total_count > 0 else 0
            
            print(f"📊 {col_name} Completeness: ({non_null_count} non-null / {total_count} total) × 100% = {completeness:.1f}%")
            
            # 2. VALIDITY SCORE
            # Formula: (Valid format values / Non-null values) × 100%
            validity = await self._compute_validity_score(col_series, col_schema.data_type)
            
            # 3. UNIQUENESS SCORE
            # Formula: (Unique values / Non-null values) × 100%
            unique_count = col_series.nunique()
            uniqueness = (unique_count / non_null_count) * 100 if non_null_count > 0 else 100
            
            print(f"📊 {col_name} Uniqueness: ({unique_count} unique / {non_null_count} non-null) × 100% = {uniqueness:.1f}%")
            
            # 4. CONSISTENCY SCORE
            # Formula: 100% - (Coefficient_of_Variation × Penalty_Factor)
            consistency = await self._compute_consistency_score(col_series, col_schema.data_type)
            
            quality_metrics[col_name] = {
                'completeness': completeness,
                'validity': validity,
                'uniqueness': uniqueness,
                'consistency': consistency,
                # Store calculation details for UI display
                'calculation_details': {
                    'total_count': total_count,
                    'null_count': null_count,
                    'non_null_count': non_null_count,
                    'unique_count': unique_count,
                    'completeness_formula': f"({non_null_count} / {total_count}) × 100%",
                    'uniqueness_formula': f"({unique_count} / {non_null_count}) × 100%"
                }
            }
        
        return quality_metrics
    
    async def _compute_validity_score(self, series: pd.Series, data_type: DataType) -> float:
        """Compute validity score based on data type compliance"""
        if series.count() == 0:
            return 100.0
        
        valid_count = 0
        total_count = series.count()
        
        for value in series.dropna():
            if await self._is_valid_for_type(value, data_type):
                valid_count += 1
        
        return (valid_count / total_count) * 100 if total_count > 0 else 100.0
    
    async def _is_valid_for_type(self, value: Any, data_type: DataType) -> bool:
        """Check if value is valid for the specified data type"""
        try:
            if pd.isna(value):
                return True
            
            # FIXED: Handle whole number type
            if data_type in [DataType.INTEGER, 'whole_number']:
                # Check if it's a whole number (integer)
                float_val = float(value)
                return float_val.is_integer()
            elif data_type == DataType.FLOAT:
                float(value)
                return True
            elif data_type == DataType.EMAIL:
                import re
                pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                return bool(re.match(pattern, str(value)))
            elif data_type == DataType.PHONE:
                import re
                # Improved phone validation
                pattern = r'^[\+]?[\d\s\-\(\)\.]{7,}$'
                return bool(re.match(pattern, str(value).replace(' ', '')))
            elif data_type in [DataType.DATE, DataType.DATETIME]:
                pd.to_datetime(value, errors='raise')
                return True
            else:
                return True  # String and other types are generally valid
                
        except (ValueError, TypeError):
            return False
    
    async def _compute_consistency_score(self, series: pd.Series, data_type: DataType) -> float:
        """Compute consistency score for format patterns"""
        if series.count() == 0:
            return 100.0
        
        non_null_values = series.dropna()
        if len(non_null_values) == 0:
            return 100.0
        
        # Check length consistency for strings
        if data_type in [DataType.STRING, DataType.EMAIL, DataType.PHONE]:
            lengths = [len(str(val)) for val in non_null_values]
            if len(set(lengths)) == 1:
                return 100.0  # All same length
            else:
                # Calculate consistency based on length variation
                length_std = np.std(lengths)
                length_mean = np.mean(lengths)
                cv = length_std / length_mean if length_mean > 0 else 0
                return max(0, 100 - (cv * 50))  # Reduce score based on coefficient of variation
        
        # Special handling for phone numbers
        if data_type == DataType.PHONE:
            # Check format consistency
            import re
            formats = set()
            for val in non_null_values.head(20):  # Sample first 20
                val_str = str(val).strip()
                # Classify format patterns
                if re.match(r'^\d{10}$', val_str):
                    formats.add('10_digits')
                elif re.match(r'^\(\d{3}\)\s?\d{3}-\d{4}$', val_str):
                    formats.add('formatted_us')
                elif re.match(r'^\d{3}-\d{3}-\d{4}$', val_str):
                    formats.add('dashed_us')
                else:
                    formats.add('other')
            
            # More formats = less consistent
            consistency = max(0, 100 - (len(formats) - 1) * 25)
            return consistency
        
        return 90.0  # Default good consistency score
    
    async def _analyze_patterns(self, df: pd.DataFrame, schema: TableSchema) -> Dict[str, List[str]]:
        """Analyze data patterns in each column"""
        patterns = {}
        
        for col_schema in schema.columns:
            col_name = col_schema.name
            if col_name not in df.columns:
                continue
            
            col_patterns = []
            non_null_values = df[col_name].dropna()
            
            if len(non_null_values) > 0:
                # Check for common patterns
                if col_schema.data_type == DataType.STRING:
                    # Length patterns
                    lengths = [len(str(val)) for val in non_null_values]
                    if len(set(lengths)) <= 3:
                        col_patterns.append(f"Consistent length: {list(set(lengths))}")
                    
                    # Case patterns
                    all_upper = all(str(val).isupper() for val in non_null_values if str(val).isalpha())
                    all_lower = all(str(val).islower() for val in non_null_values if str(val).isalpha())
                    if all_upper:
                        col_patterns.append("All uppercase")
                    elif all_lower:
                        col_patterns.append("All lowercase")
                
                elif col_schema.data_type in [DataType.INTEGER, DataType.FLOAT, 'whole_number']:
                    # Range patterns
                    min_val = non_null_values.min()
                    max_val = non_null_values.max()
                    col_patterns.append(f"Range: {min_val} to {max_val}")
                    
                    # Check for common sequences
                    if col_schema.data_type in [DataType.INTEGER, 'whole_number']:
                        sorted_vals = sorted(non_null_values.unique())
                        if len(sorted_vals) > 3:
                            diffs = [sorted_vals[i+1] - sorted_vals[i] for i in range(len(sorted_vals)-1)]
                            if len(set(diffs)) == 1:
                                col_patterns.append(f"Sequential with step {diffs[0]}")
                
                elif col_schema.data_type == DataType.PHONE:
                    # Phone number patterns
                    import re
                    format_counts = {'10_digit': 0, 'formatted': 0, 'international': 0, 'other': 0}
                    
                    for val in non_null_values.head(20):
                        val_str = str(val).strip()
                        if re.match(r'^\d{10}$', val_str):
                            format_counts['10_digit'] += 1
                        elif re.match(r'^\(\d{3}\)\s?\d{3}-\d{4}$', val_str):
                            format_counts['formatted'] += 1
                        elif val_str.startswith('+'):
                            format_counts['international'] += 1
                        else:
                            format_counts['other'] += 1
                    
                    dominant_format = max(format_counts.items(), key=lambda x: x[1])
                    if dominant_format[1] > 0:
                        col_patterns.append(f"Primary format: {dominant_format[0]} ({dominant_format[1]} samples)")
            
            patterns[col_name] = col_patterns
        
        return patterns
    
    async def _generate_column_profiles(
        self, 
        df: pd.DataFrame, 
        schema: TableSchema,
        basic_stats: Dict[str, Dict[str, Any]],
        quality_metrics: Dict[str, Dict[str, float]],
        patterns: Dict[str, List[str]]
    ) -> List[ColumnProfile]:
        """Generate detailed profiles for each column"""
        column_profiles = []
        
        for col_schema in schema.columns:
            col_name = col_schema.name
            if col_name not in df.columns:
                continue
            
            stats = basic_stats.get(col_name, {})
            quality = quality_metrics.get(col_name, {})
            col_patterns = patterns.get(col_name, [])
            
            # Detect outliers for numeric columns
            outliers = []
            if col_schema.data_type in [DataType.INTEGER, DataType.FLOAT, 'whole_number']:
                outliers = await self._detect_outliers(df[col_name])
            
            # Create histogram data for visualization
            histogram_data = await self._generate_histogram_data(df[col_name], col_schema.data_type)
            
            profile = ColumnProfile(
                column_name=col_name,
                data_type=col_schema.data_type,
                total_count=stats.get('total_count', 0),
                null_count=stats.get('null_count', 0),
                unique_count=stats.get('unique_count', 0),
                duplicate_count=stats.get('duplicate_count', 0),
                min_value=stats.get('min_value'),
                max_value=stats.get('max_value'),
                mean_value=stats.get('mean_value'),
                median_value=stats.get('median_value'),
                std_deviation=stats.get('std_deviation'),
                percentile_25=stats.get('percentile_25'),
                percentile_50=stats.get('percentile_50'),
                percentile_75=stats.get('percentile_75'),
                percentile_95=stats.get('percentile_95'),
                completeness_score=quality.get('completeness', 100),
                validity_score=quality.get('validity', 100),
                uniqueness_score=quality.get('uniqueness', 100),
                common_patterns=col_patterns,
                outliers=outliers,
                sample_values=stats.get('sample_values', []),
                value_distribution=stats.get('value_distribution', {}),
                histogram_data=histogram_data
            )
            
            column_profiles.append(profile)
        
        return column_profiles
    
    async def _detect_outliers(self, series: pd.Series) -> List[Any]:
        """Detect outliers using IQR method"""
        try:
            numeric_series = pd.to_numeric(series.dropna(), errors='coerce').dropna()
            if len(numeric_series) < 4:
                return []
            
            Q1 = numeric_series.quantile(0.25)
            Q3 = numeric_series.quantile(0.75)
            IQR = Q3 - Q1
            
            if IQR == 0:
                return []
            
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = numeric_series[(numeric_series < lower_bound) | (numeric_series > upper_bound)]
            return outliers.tolist()[:10]  # Return max 10 outliers
            
        except Exception:
            return []
    
    async def _generate_histogram_data(self, series: pd.Series, data_type: DataType) -> Optional[Dict[str, Any]]:
        """Generate histogram data for visualization"""
        try:
            if data_type in [DataType.INTEGER, DataType.FLOAT, 'whole_number']:
                numeric_series = pd.to_numeric(series.dropna(), errors='coerce').dropna()
                if len(numeric_series) > 0:
                    hist, bin_edges = np.histogram(numeric_series, bins=min(20, len(numeric_series.unique())))
                    return {
                        'bins': bin_edges.tolist(),
                        'counts': hist.tolist(),
                        'type': 'numeric'
                    }
            else:
                # For categorical data, return top categories
                value_counts = series.value_counts().head(20)
                return {
                    'categories': value_counts.index.tolist(),
                    'counts': value_counts.values.tolist(),
                    'type': 'categorical'
                }
        except Exception:
            return None
    
    async def _compute_correlations(self, df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
        """Compute correlations between numeric columns"""
        try:
            numeric_df = df.select_dtypes(include=[np.number])
            if len(numeric_df.columns) < 2:
                return {}
            
            corr_matrix = numeric_df.corr()
            
            # Convert to nested dict format
            correlations = {}
            for col1 in corr_matrix.columns:
                correlations[col1] = {}
                for col2 in corr_matrix.columns:
                    if col1 != col2:
                        correlations[col1][col2] = float(corr_matrix.loc[col1, col2])
            
            return correlations
            
        except Exception:
            return {}
    
    async def _detect_quality_issues(
        self, 
        df: pd.DataFrame, 
        schema: TableSchema,
        column_profiles: List[ColumnProfile]
    ) -> List[QualityIssue]:
        """Detect various data quality issues"""
        issues = []
        
        for profile in column_profiles:
            col_name = profile.column_name
            
            # High missing values
            if profile.completeness_score < 80:
                issues.append(QualityIssue(
                    issue_type=QualityIssueType.MISSING_VALUES,
                    severity=QualityIssueSeverity.HIGH if profile.completeness_score < 50 else QualityIssueSeverity.MEDIUM,
                    column_name=col_name,
                    description=f"Column '{col_name}' has {profile.null_count:,} missing values ({100-profile.completeness_score:.1f}%)",
                    affected_rows=profile.null_count,
                    suggested_action="Consider data imputation or validation at source",
                    auto_fixable=False
                ))
            
            # Low validity
            if profile.validity_score < 90:
                issues.append(QualityIssue(
                    issue_type=QualityIssueType.INVALID_FORMAT,
                    severity=QualityIssueSeverity.HIGH if profile.validity_score < 70 else QualityIssueSeverity.MEDIUM,
                    column_name=col_name,
                    description=f"Column '{col_name}' has invalid format in {100-profile.validity_score:.1f}% of values",
                    affected_rows=int((100-profile.validity_score)/100 * profile.total_count),
                    suggested_action="Add format validation rules",
                    auto_fixable=True
                ))
            
            # Outliers
            if len(profile.outliers) > 0:
                issues.append(QualityIssue(
                    issue_type=QualityIssueType.OUTLIERS,
                    severity=QualityIssueSeverity.MEDIUM,
                    column_name=col_name,
                    description=f"Column '{col_name}' has {len(profile.outliers)} potential outliers",
                    affected_rows=len(profile.outliers),
                    suggested_action="Review outlier values for data entry errors",
                    auto_fixable=False
                ))
            
            # High duplication (for columns that should be unique)
            uniqueness_threshold = 95  # Expected uniqueness percentage
            if profile.data_type in [DataType.EMAIL, DataType.PHONE] and profile.uniqueness_score < uniqueness_threshold:
                issues.append(QualityIssue(
                    issue_type=QualityIssueType.DUPLICATES,
                    severity=QualityIssueSeverity.MEDIUM,
                    column_name=col_name,
                    description=f"Column '{col_name}' has {profile.duplicate_count:,} duplicate values",
                    affected_rows=profile.duplicate_count,
                    suggested_action="Remove or flag duplicate entries",
                    auto_fixable=True
                ))
        
        return issues
    
    async def _compute_overall_quality_scores(
        self, 
        column_profiles: List[ColumnProfile],
        quality_issues: List[QualityIssue]
    ) -> Dict[str, float]:
        """Compute overall quality scores"""
        if not column_profiles:
            return {
                'overall': 0,
                'completeness': 0,
                'validity': 0,
                'consistency': 0,
                'accuracy': 0
            }
        
        # Average scores across all columns
        completeness = sum(p.completeness_score for p in column_profiles) / len(column_profiles)
        validity = sum(p.validity_score for p in column_profiles) / len(column_profiles)
        
        # Consistency score (simplified)
        consistency = 90.0  # Placeholder - would be computed based on format consistency
        
        # Accuracy score based on outliers and issues
        total_rows = sum(p.total_count for p in column_profiles)
        affected_rows = sum(issue.affected_rows for issue in quality_issues if issue.issue_type in [QualityIssueType.OUTLIERS, QualityIssueType.INVALID_FORMAT])
        accuracy = ((total_rows - affected_rows) / total_rows) * 100 if total_rows > 0 else 100
        
        # Overall score (weighted average)
        overall = (completeness * 0.3 + validity * 0.3 + consistency * 0.2 + accuracy * 0.2)
        
        return {
            'overall': round(overall, 1),
            'completeness': round(completeness, 1),
            'validity': round(validity, 1),
            'consistency': round(consistency, 1),
            'accuracy': round(accuracy, 1)
        }