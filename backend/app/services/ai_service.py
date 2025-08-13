# Complete: backend/app/services/ai_service.py
import os
import json
import pandas as pd
from typing import List, Dict, Any, Optional
import re
import asyncio
from app.models.schemas import DataType

class AIService:
    def __init__(self):
        self.use_local_llm = os.getenv("USE_LOCAL_LLM", "false").lower() == "true"
        self.openai_client = None
        
        if not self.use_local_llm:
            # OpenAI setup - Initialize lazily to avoid startup errors
            self.api_key = os.getenv("OPENAI_API_KEY")
            if not self.api_key or self.api_key == "your_openai_api_key_here":
                print("⚠️  WARNING: OPENAI_API_KEY not properly configured")
                self.api_key = None
            self.model = "gpt-4"
        else:
            # Ollama setup
            self.ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
            self.model = "llama2"
            self.api_key = None
    
    def _get_openai_client(self):
        """Lazy initialization of OpenAI client"""
        if self.openai_client is None and self.api_key:
            try:
                from openai import OpenAI
                self.openai_client = OpenAI(api_key=self.api_key)
            except Exception as e:
                print(f"⚠️  WARNING: Failed to initialize OpenAI client: {e}")
                self.openai_client = None
        return self.openai_client
    
    async def detect_headers(self, preview_rows: List[List[str]]) -> Dict[str, Any]:
        """
        Use AI to detect if the first row contains headers
        """
        try:
            if len(preview_rows) < 2:
                return {
                    'has_headers': True,
                    'confidence': 50,
                    'reasoning': "Insufficient data to determine headers"
                }
            
            # For now, use pattern-based detection
            # TODO: Implement actual AI inference when client is stable
            return self._fallback_header_detection(preview_rows)
            
        except Exception as e:
            # Fallback to pattern-based detection
            return self._fallback_header_detection(preview_rows)
    
    async def infer_data_types(self, column_names: List[str], df_sample: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """
        Use AI to infer data types for each column
        """
        results = {}
        
        for column_name in column_names:
            try:
                if column_name not in df_sample.columns:
                    continue
                
                sample_data = df_sample[column_name].dropna().head(20).tolist()
                
                # Use pattern-based detection for now
                # TODO: Implement actual AI inference when client is stable
                pattern_result = self._pattern_based_inference(sample_data)
                
                results[column_name] = pattern_result
                
            except Exception as e:
                # Fallback to string type
                results[column_name] = {
                    'data_type': DataType.STRING,
                    'confidence': 50,
                    'reasoning': f"Error during inference: {str(e)}"
                }
        
        return results
    
    def _pattern_based_inference(self, sample_values: List[Any]) -> Dict[str, Any]:
        """
        Pattern-based data type inference as fallback
        """
        if not sample_values:
            return {'data_type': DataType.STRING, 'confidence': 50, 'reasoning': 'No sample data'}
        
        # Convert to strings for pattern matching
        str_values = [str(v) for v in sample_values if v is not None and str(v).strip()]
        
        if not str_values:
            return {'data_type': DataType.STRING, 'confidence': 50, 'reasoning': 'Only null values'}
        
        # Check for identifier patterns first (before numeric patterns)
        identifier_patterns = {
            'npi': r'^\d{10}$',  # NPI numbers are exactly 10 digits
            'ssn': r'^\d{3}-?\d{2}-?\d{4}$',
            'ein': r'^\d{2}-?\d{7}$',
            'zip_code': r'^\d{5}(-\d{4})?$',
            'phone': r'^[\+]?[\d\s\-\(\)]{7,}$',
            'id_code': r'^[A-Z0-9]{6,}$',
            'large_id': r'^\d{7,}$'  # Large numeric IDs (7+ digits)
        }
        
        for id_type, pattern in identifier_patterns.items():
            matches = sum(1 for val in str_values if re.match(pattern, val))
            confidence = (matches / len(str_values)) * 100
            
            if confidence > 70:
                return {
                    'data_type': DataType.IDENTIFIER,
                    'confidence': confidence,
                    'reasoning': f'Identifier pattern: {matches}/{len(str_values)} values match {id_type} pattern'
                }
        
        # Check for other patterns (email, url, etc.)
        patterns = {
            DataType.EMAIL: r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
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
        
        # Check for numeric types (but with identifier detection)
        try:
            numeric_count = 0
            float_count = 0
            large_numbers = 0  # Track large numbers that might be identifiers
            
            for val in str_values:
                try:
                    num_val = float(val)
                    numeric_count += 1
                    if '.' in val or 'e' in val.lower():
                        float_count += 1
                    # Check if it's a large number that might be an identifier
                    if num_val > 1000000 and num_val == int(num_val):
                        large_numbers += 1
                except ValueError:
                    pass
            
            if numeric_count > 0:
                numeric_confidence = (numeric_count / len(str_values)) * 100
                
                if numeric_confidence > 80:
                    # If most numbers are large integers, might be identifiers
                    if large_numbers / numeric_count > 0.8:
                        return {
                            'data_type': DataType.IDENTIFIER,
                            'confidence': numeric_confidence,
                            'reasoning': f'Large numeric identifier: {large_numbers}/{numeric_count} are large integers (likely IDs)'
                        }
                    elif float_count > 0:
                        return {
                            'data_type': DataType.FLOAT,
                            'confidence': numeric_confidence,
                            'reasoning': f'Numeric pattern: {numeric_count}/{len(str_values)} are numeric, {float_count} contain decimals'
                        }
                    else:
                        return {
                            'data_type': DataType.INTEGER,
                            'confidence': numeric_confidence,
                            'reasoning': f'Integer pattern: {numeric_count}/{len(str_values)} are integers'
                        }
        except Exception:
            pass
        
        # Check for boolean
        boolean_values = {'true', 'false', '1', '0', 'yes', 'no', 't', 'f'}
        boolean_matches = sum(1 for val in str_values if val.lower() in boolean_values)
        if boolean_matches / len(str_values) > 0.8:
            return {
                'data_type': DataType.BOOLEAN,
                'confidence': (boolean_matches / len(str_values)) * 100,
                'reasoning': f'Boolean pattern: {boolean_matches}/{len(str_values)} are boolean-like values'
            }
        
        # Default to string
        return {
            'data_type': DataType.STRING,
            'confidence': 70,
            'reasoning': 'No specific patterns detected, defaulting to string'
        }
    
    def _fallback_header_detection(self, preview_rows: List[List[str]]) -> Dict[str, Any]:
        """
        Fallback header detection using simple heuristics
        """
        if len(preview_rows) < 2:
            return {
                'has_headers': True,
                'confidence': 50,
                'reasoning': "Insufficient data, assuming headers present"
            }
        
        first_row = preview_rows[0]
        second_row = preview_rows[1] if len(preview_rows) > 1 else []
        
        # Simple heuristics
        header_indicators = 0
        total_checks = 0
        
        for i, (first_val, second_val) in enumerate(zip(first_row, second_row)):
            total_checks += 1
            
            # Check if first row value looks like a header
            if isinstance(first_val, str):
                # Contains letters and is not purely numeric
                if re.search(r'[a-zA-Z]', first_val) and not first_val.replace('.', '').isdigit():
                    header_indicators += 1
                
                # Common header words
                header_words = ['name', 'id', 'date', 'time', 'email', 'phone', 'address', 'age', 'price', 'amount']
                if any(word in first_val.lower() for word in header_words):
                    header_indicators += 1
        
        confidence = (header_indicators / max(total_checks, 1)) * 100 if total_checks > 0 else 50
        has_headers = confidence > 60
        
        return {
            'has_headers': has_headers,
            'confidence': confidence,
            'reasoning': f"Heuristic analysis: {header_indicators}/{total_checks} columns suggest headers"
        }
    
    async def test_connection(self) -> bool:
        """
        Test if AI service is available
        """
        try:
            if self.use_local_llm:
                # Test Ollama connection
                try:
                    import aiohttp
                    async with aiohttp.ClientSession() as session:
                        async with session.get(f"{self.ollama_host}/api/tags") as response:
                            return response.status == 200
                except:
                    return False
            else:
                # Test OpenAI connection
                client = self._get_openai_client()
                return client is not None
        except Exception:
            return False