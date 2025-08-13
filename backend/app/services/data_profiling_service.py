# Complete: backend/app/services/data_profiling_service.py
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import asyncio
from datetime import datetime
import json
import re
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
    
    async def _load_full_dataset(self, file_path: str, encoding: str, delimiter: str, schema: TableSchema) -> pd.DataFrame:
        """Load the complete dataset with proper data types"""
        try:
            print(f"🔍 Loading dataset from: {file_path}")
            print(f"🔍 Schema has {len(schema.columns)} columns")
            
            # First, read the CSV as strings to avoid type conversion issues
            df = pd.read_csv(
                file_path,
                encoding=encoding,
                delimiter=delimiter,
                header=0 if schema.has_header else None,
                dtype=str,  # Read everything as string first
                keep_default_na=True,
                na_values=['', 'NULL', 'null', 'N/A', 'n/a', 'NA', 'na']
            )
            
            print(f"🔍 Initial load: {df.shape} - columns: {list(df.columns)}")
            
            # Set column names if no header
            if not schema.has_header:
                df.columns = [col.name for col in schema.columns]
            
            print(f"🔍 Converting data types based on schema...")
            
            # Now convert data types column by column with better error handling
            for i, col_schema in enumerate(schema.columns):
                col_name = col_schema.name
                if col_name not in df.columns:
                    print(f"⚠️ Column '{col_name}' from schema not found in dataframe")
                    continue
                
                print(f"🔄 Converting column '{col_name}' to {col_schema.data_type}")
                
                try:
                    if col_schema.data_type == DataType.INTEGER:
                        print(f"🔢 Converting '{col_name}' to integer...")
                        print(f"🔍 Sample values before conversion: {df[col_name].dropna().head().tolist()}")
                        
                        # Convert to numeric first, then to nullable integer
                        numeric_vals = pd.to_numeric(df[col_name], errors='coerce')
                        df[col_name] = numeric_vals.astype('Int64')
                        
                        # Show result
                        non_null_count = df[col_name].dropna().count()
                        print(f"✅ Converted '{col_name}' to Int64: {non_null_count} non-null values")
                        print(f"🔍 Sample converted values: {df[col_name].dropna().head().tolist()}")
                        
                    elif col_schema.data_type == DataType.FLOAT:
                        print(f"🔢 Converting '{col_name}' to float...")
                        print(f"🔍 Sample values before conversion: {df[col_name].dropna().head().tolist()}")
                        
                        # Convert to float
                        df[col_name] = pd.to_numeric(df[col_name], errors='coerce')
                        
                        # Show result
                        non_null_count = df[col_name].dropna().count()
                        print(f"✅ Converted '{col_name}' to float64: {non_null_count} non-null values")
                        print(f"🔍 Sample converted values: {df[col_name].dropna().head().tolist()}")
                        
                    elif col_schema.data_type in [DataType.DATE, DataType.DATETIME]:
                        print(f"📅 Converting '{col_name}' to datetime...")
                        # Convert to datetime
                        df[col_name] = pd.to_datetime(df[col_name], errors='coerce')
                        print(f"✅ Converted '{col_name}' to datetime")
                        
                    elif col_schema.data_type == DataType.BOOLEAN:
                        print(f"✓ Converting '{col_name}' to boolean...")
                        # Convert boolean-like strings to actual booleans
                        df[col_name] = df[col_name].map(self._convert_to_boolean)
                        print(f"✅ Converted '{col_name}' to boolean")
                        
                    else:
                        print(f"📝 Keeping '{col_name}' as string ({col_schema.data_type})")
                        # For other types (STRING, EMAIL, PHONE, etc.), keep as string
                    
                except Exception as e:
                    print(f"❌ Failed to convert column '{col_name}' to {col_schema.data_type}: {e}")
                    print(f"🔍 Sample problematic values: {df[col_name].dropna().head().tolist()}")
                    # Keep the column as string if conversion fails
                    continue
            
            print(f"📊 Final dataset loaded: {len(df)} rows, {len(df.columns)} columns")
            print(f"📊 Final column data types:")
            for col in df.columns:
                dtype = df[col].dtype
                non_null = df[col].dropna().count()
                print(f"📊   {col}: {dtype} ({non_null} non-null values)")
            
            return df
            
        except Exception as e:
            print(f"❌ Error loading dataset: {e}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Failed to load dataset: {str(e)}")
    
    def _convert_to_boolean(self, value):
        """Convert string values to boolean"""
        if pd.isna(value) or value == '':
            return None
        
        str_val = str(value).lower().strip()
        if str_val in ['true', '1', 'yes', 't', 'y']:
            return True
        elif str_val in ['false', '0', 'no', 'f', 'n']:
            return False
        else:
            return None
    
    async def _compute_basic_statistics(self, df: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Compute basic statistics for all columns"""
        stats = {}
        
        print(f"🔍 DEBUG: DataFrame info:")
        print(f"🔍 Shape: {df.shape}")
        print(f"🔍 Columns: {list(df.columns)}")
        print(f"🔍 Data types: {dict(df.dtypes)}")
        
        for column in df.columns:
            print(f"\n📊 Processing column '{column}':")
            print(f"📊 Dtype: {df[column].dtype}")
            print(f"📊 Sample values: {df[column].head().tolist()}")
            
            col_stats = {
                'total_count': len(df),
                'null_count': int(df[column].isnull().sum()),
                'unique_count': int(df[column].nunique()),
                'duplicate_count': int(len(df) - df[column].nunique()) if not df[column].isnull().all() else 0
            }
            
            # Try multiple approaches to detect and handle numeric data
            is_numeric = False
            numeric_values = None
            
            # Method 1: Check pandas dtype
            if df[column].dtype in ['int64', 'Int64', 'float64', 'float32']:
                print(f"📊 Method 1: Column is numeric by dtype")
                is_numeric = True
                numeric_values = df[column].dropna()
            
            # Method 2: Check with pandas is_numeric_dtype
            elif pd.api.types.is_numeric_dtype(df[column]):
                print(f"📊 Method 2: Column is numeric by pandas check")
                is_numeric = True
                numeric_values = df[column].dropna()
            
            # Method 3: Try to convert to numeric
            else:
                print(f"📊 Method 3: Attempting to convert to numeric")
                try:
                    # Try to convert non-null values to numeric
                    test_conversion = pd.to_numeric(df[column].dropna(), errors='coerce')
                    # Check if we got any valid numeric values
                    valid_numeric = test_conversion.dropna()
                    
                    print(f"📊 Conversion test: {len(test_conversion)} total, {len(valid_numeric)} valid numeric")
                    
                    # If we have at least 50% valid numeric values, treat as numeric
                    if len(valid_numeric) > 0 and len(valid_numeric) >= len(test_conversion) * 0.5:
                        print(f"📊 Column has sufficient numeric content ({len(valid_numeric)}/{len(test_conversion)})")
                        is_numeric = True
                        numeric_values = valid_numeric
                    else:
                        print(f"📊 Column has insufficient numeric content")
                        
                except Exception as e:
                    print(f"📊 Conversion failed: {e}")
            
            # Compute numeric statistics if we determined the column is numeric
            if is_numeric and numeric_values is not None and len(numeric_values) > 0:
                try:
                    print(f"✅ Computing numeric statistics for '{column}' with {len(numeric_values)} values")
                    
                    # Ensure we're working with float values for calculations
                    calc_values = numeric_values.astype(float)
                    
                    min_val = float(calc_values.min())
                    max_val = float(calc_values.max())
                    mean_val = float(calc_values.mean())
                    median_val = float(calc_values.median())
                    std_val = float(calc_values.std()) if len(calc_values) > 1 else 0.0
                    
                    col_stats.update({
                        'min_value': min_val,
                        'max_value': max_val,
                        'mean_value': mean_val,
                        'median_value': median_val,
                        'std_deviation': std_val,
                        'percentile_25': float(calc_values.quantile(0.25)),
                        'percentile_50': float(calc_values.quantile(0.50)),
                        'percentile_75': float(calc_values.quantile(0.75)),
                        'percentile_95': float(calc_values.quantile(0.95))
                    })
                    
                    print(f"✅ Numeric stats computed: min={min_val}, max={max_val}, mean={mean_val:.2f}")
                    
                except Exception as e:
                    print(f"❌ Error computing numeric stats for column '{column}': {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"📝 Column '{column}' treated as non-numeric")
            
            # Value distribution (top 10 most common values)
            try:
                value_counts = df[column].value_counts().head(10)
                col_stats['value_distribution'] = {str(k): int(v) for k, v in value_counts.to_dict().items()}
            except Exception as e:
                print(f"⚠️ Error computing value distribution for '{column}': {e}")
                col_stats['value_distribution'] = {}
            
            # Sample values
            try:
                sample_values = df[column].dropna().head(10).tolist()
                col_stats['sample_values'] = [str(val) if not pd.isna(val) else None for val in sample_values]
            except Exception as e:
                print(f"⚠️ Error getting sample values for '{column}': {e}")
                col_stats['sample_values'] = []
            
            stats[column] = col_stats
            print(f"📊 Final stats for '{column}': {col_stats.keys()}")
        
        return stats
    
    async def _assess_data_quality(self, df: pd.DataFrame, schema: TableSchema) -> Dict[str, Dict[str, float]]:
        """Assess data quality metrics"""
        quality_metrics = {}
        
        for col_schema in schema.columns:
            col_name = col_schema.name
            if col_name not in df.columns:
                continue
                
            col_series = df[col_name]
            
            # Completeness (percentage of non-null values)
            completeness = (col_series.count() / len(df)) * 100
            
            # Validity (percentage of values that match expected data type)
            validity = await self._compute_validity_score(col_series, col_schema.data_type)
            
            # Uniqueness (for columns that should be unique)
            uniqueness = (col_series.nunique() / col_series.count()) * 100 if col_series.count() > 0 else 100
            
            # Consistency (format consistency for text fields)
            consistency = await self._compute_consistency_score(col_series, col_schema.data_type)
            
            quality_metrics[col_name] = {
                'completeness': completeness,
                'validity': validity,
                'uniqueness': uniqueness,
                'consistency': consistency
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
            
            if data_type == DataType.INTEGER:
                int(value)
                return True
            elif data_type == DataType.FLOAT:
                float(value)
                return True
            elif data_type == DataType.BOOLEAN:
                return str(value).lower() in ['true', 'false', '1', '0', 'yes', 'no', 't', 'f']
            elif data_type == DataType.EMAIL:
                pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                return bool(re.match(pattern, str(value)))
            elif data_type == DataType.PHONE:
                pattern = r'^[\+]?[\d\s\-\(\)]{7,}$'
                return bool(re.match(pattern, str(value)))
            elif data_type in [DataType.DATE, DataType.DATETIME]:
                pd.to_datetime(value, errors='raise')
                return True
            elif data_type == DataType.CURRENCY:
                pattern = r'^[\$€£¥]?[\d,]+\.?\d*$'
                return bool(re.match(pattern, str(value).replace(' ', '')))
            elif data_type == DataType.URL:
                pattern = r'^https?://[^\s/$.?#].[^\s]*$'
                return bool(re.match(pattern, str(value)))
            else:
                return True  # String and other types are generally valid
                
        except (ValueError, TypeError):
            return False
    
    async def _compute_consistency_score(self, series: pd.Series, data_type: DataType) -> float:
        """Compute consistency score for format patterns"""
        if series.count() == 0:
            return 100.0
        
        # For now, return a basic consistency score
        # In a full implementation, this would check format patterns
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
                
                elif col_schema.data_type in [DataType.INTEGER, DataType.FLOAT]:
                    # Range patterns
                    min_val = non_null_values.min()
                    max_val = non_null_values.max()
                    col_patterns.append(f"Range: {min_val} to {max_val}")
                    
                    # Check for common sequences
                    if col_schema.data_type == DataType.INTEGER:
                        sorted_vals = sorted(non_null_values.unique())
                        if len(sorted_vals) > 3:
                            diffs = [sorted_vals[i+1] - sorted_vals[i] for i in range(len(sorted_vals)-1)]
                            if len(set(diffs)) == 1:
                                col_patterns.append(f"Sequential with step {diffs[0]}")
            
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
            if col_schema.data_type in [DataType.INTEGER, DataType.FLOAT]:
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
            # Convert to numeric, handling nullable integers and other numeric types
            numeric_series = pd.to_numeric(series.dropna(), errors='coerce').dropna()
            
            print(f"📊 Outlier detection: {len(series)} total values, {len(numeric_series)} numeric values")
            
            if len(numeric_series) < 4:
                print(f"📊 Too few numeric values ({len(numeric_series)}) for outlier detection")
                return []
            
            Q1 = numeric_series.quantile(0.25)
            Q3 = numeric_series.quantile(0.75)
            IQR = Q3 - Q1
            
            print(f"📊 IQR analysis: Q1={Q1}, Q3={Q3}, IQR={IQR}")
            
            if IQR == 0:
                print(f"📊 IQR is 0, no outliers detected")
                return []
            
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = numeric_series[(numeric_series < lower_bound) | (numeric_series > upper_bound)]
            print(f"📊 Found {len(outliers)} outliers (bounds: {lower_bound} - {upper_bound})")
            
            return outliers.tolist()[:10]  # Return max 10 outliers
            
        except Exception as e:
            print(f"❌ Error in outlier detection: {e}")
            return []
    
    async def _generate_histogram_data(self, series: pd.Series, data_type: DataType) -> Optional[Dict[str, Any]]:
        """Generate histogram data for visualization"""
        try:
            if data_type in [DataType.INTEGER, DataType.FLOAT]:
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