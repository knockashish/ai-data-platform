import os
import pandas as pd
from typing import List, Dict, Any
import re
from app.models.schemas import DataType

class AIService:
    def __init__(self):
        # Don't initialize any external clients at startup
        self.use_local_llm = os.getenv("USE_LOCAL_LLM", "false").lower() == "true"
        print("✅ AI Service initialized in enhanced mode")
    
    async def detect_headers(self, preview_rows: List[List[str]]) -> Dict[str, Any]:
        """Use pattern-based header detection"""
        return self._fallback_header_detection(preview_rows)
    
    async def infer_data_types(self, column_names: List[str], df_sample: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Use pattern-based type inference with empty column handling"""
        results = {}
        for column_name in column_names:
            if column_name in df_sample.columns:
                sample_data = df_sample[column_name].dropna().head(20).tolist()
                results[column_name] = self._pattern_based_inference(sample_data, column_name)
            else:
                results[column_name] = {
                    'data_type': DataType.STRING,
                    'confidence': 50,
                    'reasoning': 'Column not found in data'
                }
        return results
    
    def _pattern_based_inference(self, sample_values: List[Any], column_name: str = "") -> Dict[str, Any]:
        """Pattern-based data type inference with semantic hints from column names"""
        
        # Handle empty columns
        if not sample_values:
            # Use column name to guess likely data type
            inferred_type = self._infer_from_column_name(column_name)
            return {
                'data_type': inferred_type,
                'confidence': 30,  # Low confidence for empty columns
                'reasoning': f'Empty column, inferred from name "{column_name}"'
            }
        
        str_values = [str(v) for v in sample_values if v is not None and str(v).strip()]
        if not str_values:
            inferred_type = self._infer_from_column_name(column_name)
            return {
                'data_type': inferred_type,
                'confidence': 30,
                'reasoning': f'Only null values, inferred from name "{column_name}"'
            }
        
        # Check for numeric types first
        numeric_count = 0
        float_count = 0
        for val in str_values:
            try:
                float(val)
                numeric_count += 1
                if '.' in val:
                    float_count += 1
            except ValueError:
                pass
        
        if numeric_count > 0:
            confidence = (numeric_count / len(str_values)) * 100
            if confidence > 80:
                if float_count > 0:
                    return {'data_type': DataType.FLOAT, 'confidence': confidence, 'reasoning': 'Numeric with decimals'}
                else:
                    return {'data_type': DataType.INTEGER, 'confidence': confidence, 'reasoning': 'Integer pattern'}
        
        # Check specific patterns
        patterns = {
            DataType.EMAIL: r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            DataType.PHONE: r'^[\+]?[\d\s\-\(\)]{7,}$',
            DataType.CURRENCY: r'^[\$€£¥]?[\d,]+\.?\d*$',
            DataType.URL: r'^https?://[^\s/$.?#].[^\s]*$',
            DataType.DATE: r'^\d{4}-\d{2}-\d{2}$|^\d{2}/\d{2}/\d{4}$|^\d{2}-\d{2}-\d{4}$'
        }
        
        for data_type, pattern in patterns.items():
            matches = sum(1 for val in str_values if re.match(pattern, val))
            confidence = (matches / len(str_values)) * 100
            if confidence > 70:
                return {
                    'data_type': data_type,
                    'confidence': confidence,
                    'reasoning': f'Pattern matching: {matches}/{len(str_values)} values match {data_type.value} pattern'
                }
        
        # Check for boolean
        boolean_values = {'true', 'false', '1', '0', 'yes', 'no', 't', 'f'}
        boolean_matches = sum(1 for val in str_values if val.lower() in boolean_values)
        if boolean_matches / len(str_values) > 0.8:
            return {
                'data_type': DataType.BOOLEAN,
                'confidence': (boolean_matches / len(str_values)) * 100,
                'reasoning': f'Boolean pattern: {boolean_matches}/{len(str_values)} are boolean-like values'
            }
        
        return {'data_type': DataType.STRING, 'confidence': 70, 'reasoning': 'Default to string'}
    
    def _infer_from_column_name(self, column_name: str) -> DataType:
        """Infer likely data type from column name when no data is available"""
        if not column_name:
            return DataType.STRING
        
        name_lower = column_name.lower()
        
        # Common patterns in column names
        if any(word in name_lower for word in ['email', 'mail', 'e_mail']):
            return DataType.EMAIL
        elif any(word in name_lower for word in ['phone', 'tel', 'mobile', 'cell']):
            return DataType.PHONE
        elif any(word in name_lower for word in ['date', 'time', 'created', 'updated', 'modified']):
            return DataType.DATE
        elif any(word in name_lower for word in ['age', 'count', 'number', 'qty', 'quantity', 'id']):
            return DataType.INTEGER
        elif any(word in name_lower for word in ['price', 'cost', 'amount', 'salary', 'wage', 'fee']):
            return DataType.CURRENCY
        elif any(word in name_lower for word in ['url', 'link', 'website', 'site']):
            return DataType.URL
        elif any(word in name_lower for word in ['rate', 'percent', 'ratio', 'score']):
            return DataType.FLOAT
        elif any(word in name_lower for word in ['active', 'enabled', 'flag', 'is_']):
            return DataType.BOOLEAN
        else:
            return DataType.STRING
    
    def _fallback_header_detection(self, preview_rows: List[List[str]]) -> Dict[str, Any]:
        """Simple header detection"""
        if len(preview_rows) < 2:
            return {'has_headers': True, 'confidence': 50, 'reasoning': "Insufficient data"}
        
        first_row = preview_rows[0]
        header_indicators = 0
        
        for val in first_row:
            if isinstance(val, str) and re.search(r'[a-zA-Z]', val):
                header_indicators += 1
        
        confidence = (header_indicators / len(first_row)) * 100 if first_row else 50
        return {'has_headers': confidence > 60, 'confidence': confidence, 'reasoning': 'Pattern analysis'}
    
    async def test_connection(self) -> bool:
        """Always return True for pattern-based mode"""
        return True
