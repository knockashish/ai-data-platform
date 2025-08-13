import pandas as pd
import numpy as np
import chardet
import csv
import os
from typing import List, Dict, Any, Optional, Tuple
import re
from datetime import datetime

from app.models.schemas import (
    HeaderConfig, UserSchema, TableSchema, ColumnSchema, 
    DataType, ValidationResult, PreviewData
)

class FileService:
    def __init__(self):
        self.max_preview_rows = 50
        self.max_sample_size = 10000
        
    def _filter_empty_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove columns that are completely empty or only contain whitespace
        """
        # Find columns that are not empty
        non_empty_cols = []
        for col in df.columns:
            # Check if column has any non-null, non-empty values
            values = df[col].dropna().astype(str).str.strip()
            if len(values) > 0 and not values.eq('').all():
                non_empty_cols.append(col)
        
        return df[non_empty_cols] if non_empty_cols else df
        
    async def analyze_csv_preview(self, file_path: str, encoding: str) -> Dict[str, Any]:
        """
        Analyze CSV file and return preview data with delimiter detection
        """
        try:
            # Detect delimiter
            delimiter = await self._detect_delimiter(file_path, encoding)
            
            # Read preview rows
            preview_rows = []
            total_rows = 0
            
            with open(file_path, 'r', encoding=encoding) as file:
                csv_reader = csv.reader(file, delimiter=delimiter)
                
                # Read first 50 rows for preview
                for i, row in enumerate(csv_reader):
                    if i < self.max_preview_rows:
                        # Filter out trailing empty cells
                        while row and row[-1].strip() == '':
                            row.pop()
                        preview_rows.append(row)
                    total_rows = i + 1
            
            return {
                'preview_rows': preview_rows,
                'total_rows': total_rows,
                'delimiter': delimiter,
                'encoding': encoding
            }
            
        except Exception as e:
            raise Exception(f"Failed to analyze CSV: {str(e)}")
    
    async def _detect_delimiter(self, file_path: str, encoding: str) -> str:
        """
        Detect the delimiter used in the CSV file
        """
        try:
            with open(file_path, 'r', encoding=encoding) as file:
                # Read first few lines to detect delimiter
                sample = file.read(8192)  # Read up to 8KB
                
            # Use csv.Sniffer to detect delimiter
            sniffer = csv.Sniffer()
            delimiter = sniffer.sniff(sample, delimiters=',;\t|').delimiter
            
            return delimiter
            
        except Exception:
            # Default to comma if detection fails
            return ','
    
    async def extract_column_names(
        self, 
        file_path: str, 
        encoding: str, 
        delimiter: str,
        header_config: HeaderConfig
    ) -> List[str]:
        """
        Extract column names based on header configuration
        """
        try:
            with open(file_path, 'r', encoding=encoding) as file:
                csv_reader = csv.reader(file, delimiter=delimiter)
                
                # Skip rows if needed
                for _ in range(header_config.skip_rows):
                    next(csv_reader, None)
                
                if header_config.has_headers:
                    # Skip to header row
                    for _ in range(header_config.header_row - header_config.skip_rows):
                        next(csv_reader, None)
                    
                    # Read header row
                    header_row = next(csv_reader, None)
                    if not header_row:
                        raise Exception("Header row not found")
                    
                    # Filter out trailing empty headers
                    while header_row and header_row[-1].strip() == '':
                        header_row.pop()
                    
                    # Clean column names
                    column_names = [self._clean_column_name(col) for col in header_row if col.strip()]
                    
                    # Handle duplicate column names
                    column_names = self._handle_duplicate_names(column_names)
                    
                    return column_names
                else:
                    # Generate default column names based on first data row
                    first_data_row = next(csv_reader, None)
                    if not first_data_row:
                        raise Exception("No data found in file")
                    
                    # Filter out trailing empty cells
                    while first_data_row and first_data_row[-1].strip() == '':
                        first_data_row.pop()
                    
                    return [f"Column_{i+1}" for i in range(len(first_data_row))]
                    
        except Exception as e:
            raise Exception(f"Failed to extract column names: {str(e)}")
    
    def _clean_column_name(self, name: str) -> str:
        """
        Clean and standardize column names
        """
        if not name or name.strip() == '':
            return "Unnamed_Column"
        
        # Remove extra whitespace
        name = name.strip()
        
        # Replace problematic characters
        name = re.sub(r'[^\w\s]', '_', name)
        name = re.sub(r'\s+', '_', name)
        name = re.sub(r'_+', '_', name)
        name = name.strip('_')
        
        # Ensure it doesn't start with a number
        if name and name[0].isdigit():
            name = f"Col_{name}"
        
        return name or "Unnamed_Column"
    
    def _handle_duplicate_names(self, names: List[str]) -> List[str]:
        """
        Handle duplicate column names by appending numbers
        """
        seen = {}
        result = []
        
        for name in names:
            if name in seen:
                seen[name] += 1
                result.append(f"{name}_{seen[name]}")
            else:
                seen[name] = 0
                result.append(name)
        
        return result
    
    async def load_data_sample(
        self,
        file_path: str,
        encoding: str,
        delimiter: str,
        header_config: HeaderConfig,
        sample_size: int = 1000
    ) -> pd.DataFrame:
        """
        Load a sample of data for type inference
        """
        try:
            # Determine skiprows parameter
            skiprows = header_config.skip_rows
            if header_config.has_headers:
                skiprows = header_config.header_row
            
            # Read CSV with pandas
            df = pd.read_csv(
                file_path,
                encoding=encoding,
                delimiter=delimiter,
                skiprows=skiprows if not header_config.has_headers else None,
                header=0 if header_config.has_headers else None,
                nrows=min(sample_size, self.max_sample_size),
                dtype=str,  # Read everything as string initially
                keep_default_na=False,
                na_values=['']
            )
            
            # Filter out empty columns
            df = self._filter_empty_columns(df)
            
            # If no headers, set default column names
            if not header_config.has_headers:
                df.columns = [f"Column_{i+1}" for i in range(len(df.columns))]
            
            return df
            
        except Exception as e:
            raise Exception(f"Failed to load data sample: {str(e)}")
    
    async def validate_user_schema(
        self,
        file_path: str,
        encoding: str,
        delimiter: str,
        header_config: HeaderConfig,
        user_schema: UserSchema
    ) -> TableSchema:
        """
        Validate user schema against the actual data
        """
        try:
            # Load a larger sample for validation - but use the same filtering
            df = await self.load_data_sample(
                file_path, encoding, delimiter, header_config, sample_size=5000
            )
            
            # Now the column counts should match because we're using the same filtering
            print(f"DEBUG: Loaded DF has {len(df.columns)} columns")
            print(f"DEBUG: User schema has {len(user_schema.columns)} columns")
            
            if len(user_schema.columns) != len(df.columns):
                raise ValueError(
                    f"Column count mismatch: expected {len(df.columns)}, "
                    f"got {len(user_schema.columns)}"
                )
            
            # Create validated column schemas
            validated_columns = []
            for i, user_col in enumerate(user_schema.columns):
                original_col_name = df.columns[i]
                sample_data = df.iloc[:, i].dropna()
                
                # Validate the data type makes sense
                validation_result = await self._validate_data_type(
                    sample_data, user_col.data_type
                )
                
                validated_column = ColumnSchema(
                    name=user_col.name,
                    data_type=user_col.data_type,
                    confidence_score=validation_result['confidence'],
                    sample_values=sample_data.head(5).tolist(),
                    nullable=df.iloc[:, i].isnull().any(),
                    unique=df.iloc[:, i].nunique() == len(df.iloc[:, i]),
                    description=user_col.description
                )
                validated_columns.append(validated_column)
            
            # Get total row count
            total_rows = await self._count_total_rows(file_path, encoding, header_config)
            
            return TableSchema(
                columns=validated_columns,
                row_count=total_rows,
                has_header=header_config.has_headers,
                encoding=encoding,
                delimiter=delimiter
            )
            
        except Exception as e:
            raise Exception(f"Schema validation failed: {str(e)}")
    
    async def _validate_data_type(self, sample_data: pd.Series, data_type: DataType) -> Dict[str, Any]:
        """
        Validate if the proposed data type makes sense for the sample data
        """
        if len(sample_data) == 0:
            return {'confidence': 100, 'valid': True, 'warnings': []}
        
        valid_count = 0
        total_count = len(sample_data)
        warnings = []
        
        for value in sample_data:
            if self._is_valid_for_type(str(value), data_type):
                valid_count += 1
        
        confidence = (valid_count / total_count) * 100
        
        if confidence < 70:
            warnings.append(
                f"Only {confidence:.1f}% of values match the {data_type} format"
            )
        
        return {
            'confidence': confidence,
            'valid': confidence >= 50,  # At least 50% should match
            'warnings': warnings
        }
    
    def _is_valid_for_type(self, value: str, data_type: DataType) -> bool:
        """
        Check if a value is valid for a specific data type
        """
        if pd.isna(value) or value == '':
            return True  # Null values are valid for any type
        
        try:
            if data_type == DataType.INTEGER:
                int(value)
                return True
            elif data_type == DataType.FLOAT:
                float(value)
                return True
            elif data_type == DataType.BOOLEAN:
                return value.lower() in ['true', 'false', '1', '0', 'yes', 'no', 't', 'f']
            elif data_type == DataType.DATE:
                pd.to_datetime(value, errors='raise')
                return True
            elif data_type == DataType.DATETIME:
                pd.to_datetime(value, errors='raise')
                return True
            elif data_type == DataType.EMAIL:
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                return bool(re.match(email_pattern, value))
            elif data_type == DataType.PHONE:
                phone_pattern = r'^[\+]?[\d\s\-\(\)]{7,}$'
                return bool(re.match(phone_pattern, value))
            elif data_type == DataType.CURRENCY:
                currency_pattern = r'^[\$€£¥]?[\d,]+\.?\d*$'
                return bool(re.match(currency_pattern, value.replace(' ', '')))
            elif data_type == DataType.URL:
                url_pattern = r'^https?://[^\s/$.?#].[^\s]*$'
                return bool(re.match(url_pattern, value))
            else:  # STRING, JSON, CUSTOM
                return True
                
        except (ValueError, TypeError):
            return False
    
    async def _count_total_rows(self, file_path: str, encoding: str, header_config: HeaderConfig) -> int:
        """
        Count total number of data rows in the file
        """
        try:
            with open(file_path, 'r', encoding=encoding) as file:
                total_lines = sum(1 for _ in file)
            
            # Subtract header and skipped rows
            data_rows = total_lines - header_config.skip_rows
            if header_config.has_headers:
                data_rows -= 1  # Subtract header row
            
            return max(0, data_rows)
            
        except Exception as e:
            raise Exception(f"Failed to count rows: {str(e)}")
