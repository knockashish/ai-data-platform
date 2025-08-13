// src/types/index.ts
export type ProcessingStep = 'upload' | 'preview' | 'schema' | 'profiling' | 'complete';

export type DataType = 
  | 'string' 
  | 'whole_number'  // FIXED: Added user-friendly "whole number" type
  | 'integer' 
  | 'float' 
  | 'identifier'  // Add this
  | 'date' 
  | 'datetime' 
  | 'boolean' 
  | 'email' 
  | 'phone' 
  | 'currency' 
  | 'url' 
  | 'json' 
  | 'custom';

export interface FileData {
  file_id: string;
  filename: string;
  size: number;
  preview: string[][];
  detected_header: boolean;
  header_confidence: number;
  encoding: string;
  delimiter: string;
}

export interface ColumnSchema {
  name: string;
  data_type: DataType;
  confidence_score: number;
  sample_values: any[];
  nullable: boolean;
  unique: boolean;
  description?: string;
}

export interface TableSchema {
  columns: ColumnSchema[];
  row_count: number;
  has_header: boolean;
  encoding: string;
  delimiter: string;
}

export interface HeaderConfig {
  has_headers: boolean;
  header_row: number;
  skip_rows: number;
}

export interface UserColumnEdit {
  name: string;
  data_type: DataType;
  description?: string;
}

export interface UserSchema {
  columns: UserColumnEdit[];
}

export interface ApiResponse<T> {
  status: string;
  message?: string;
  data?: T;
  error?: string;
}

export interface UploadResponse {
  file_id: string;
  filename: string;
  size: number;
  preview: string[][];
  detected_header: boolean;
  header_confidence: number;
  encoding: string;
  delimiter: string;
}

export interface HeaderConfirmResponse {
  schema: TableSchema;  // Keep as 'schema' for backend compatibility
  column_count: number;
  row_count: number;
}

export interface SchemaFinalizeResponse {
  status: string;
  message: string;
  schema: TableSchema;  // Keep as 'schema' for backend compatibility
  next_step: string;
}

// === PROFILING TYPES ===

export interface ColumnProfile {
  column_name: string;
  data_type: string;
  total_count: number;
  null_count: number;
  unique_count: number;
  duplicate_count: number;
  
  // Numeric statistics (optional - only for numeric columns)
  min_value?: number | null;
  max_value?: number | null;
  mean_value?: number | null;
  median_value?: number | null;
  mode_value?: any | null;
  std_deviation?: number | null;
  
  // Percentiles (optional - only for numeric columns)
  percentile_25?: number | null;
  percentile_50?: number | null;
  percentile_75?: number | null;
  percentile_95?: number | null;
  
  // Quality metrics
  completeness_score: number;
  validity_score: number;
  uniqueness_score: number;
  consistency_score?: number | null;
  
  // Patterns and anomalies
  common_patterns: string[];
  outliers: any[];
  sample_values: any[];
  
  // Distribution data
  value_distribution: Record<string, number>;
  histogram_data?: {
    bins?: number[];
    counts?: number[];
    categories?: string[];
    type: 'numeric' | 'categorical';
  } | null;
}

export interface QualityIssue {
  issue_type: string;
  severity: string;
  column_name?: string | null;
  description: string;
  affected_rows: number;
  suggested_action: string;
  auto_fixable: boolean;
}

export interface DataProfile {
  file_id: string;
  schema_id: string;
  total_rows: number;
  total_columns: number;
  
  // Overall quality scores
  overall_quality_score: number;
  completeness_score: number;
  validity_score: number;
  consistency_score: number;
  accuracy_score: number;
  
  // Column profiles
  column_profiles: ColumnProfile[];
  
  // Cross-column analysis
  correlations: Record<string, Record<string, number>>;
  
  // Quality issues
  quality_issues: QualityIssue[];
  
  // Metadata
  profiling_timestamp?: string;
  processing_time_seconds: number;
}

export interface ProfilingProgress {
  stage: string;
  completed: boolean;
  message: string;
  timestamp: string;
}

export interface ProfilingStatus {
  status: 'running' | 'completed' | 'failed';
  progress: ProfilingProgress[];
  current_stage?: string | null;
  completion_percentage: number;
  estimated_time_remaining?: number | null;
  error_message?: string;
}

// Additional types for UI components
export type QualityScoreLevel = 'excellent' | 'good' | 'needs-attention';

export interface ProfilingResultsProps {
  profileData: DataProfile;
  onContinue: () => void;
  onDownload?: () => void;
  fileData: FileData;
}

export interface ColumnCardProps {
  column: ColumnProfile;
  onClick: () => void;
}

export interface ColumnDetailModalProps {
  column: ColumnProfile;
  onClose: () => void;
}

// === UPDATED DATA TYPE OPTIONS WITH WHOLE NUMBER ===

export const DATA_TYPE_OPTIONS: { value: DataType; label: string; description: string }[] = [
  { value: 'string', label: 'Text', description: 'Text data and characters' },
  { value: 'whole_number', label: 'Whole Number', description: 'Integers without decimals (1, 2, 3...)' },
  { value: 'integer', label: 'Integer', description: 'Whole numbers (technical)' },
  { value: 'float', label: 'Decimal Number', description: 'Numbers with decimal points' },
  { value: 'identifier', label: 'Identifier', description: 'IDs, codes, reference numbers' }, // New option
  { value: 'date', label: 'Date', description: 'Date values (YYYY-MM-DD)' },
  { value: 'datetime', label: 'Date & Time', description: 'Date and time values' },
  { value: 'boolean', label: 'Yes/No', description: 'True/False or Yes/No values' },
  { value: 'email', label: 'Email Address', description: 'Email addresses' },
  { value: 'phone', label: 'Phone Number', description: 'Phone numbers' },
  { value: 'currency', label: 'Currency', description: 'Monetary values' },
  { value: 'url', label: 'Website URL', description: 'Web addresses' },
  { value: 'json', label: 'JSON Data', description: 'JSON objects' },
  { value: 'custom', label: 'Custom', description: 'Custom data type' }
];

export const getDataTypeColor = (dataType: DataType): string => {
  const colors: Record<DataType, string> = {
    string: 'bg-blue-100 text-blue-800',
    whole_number: 'bg-green-100 text-green-800',  // FIXED: Added color for whole number
    integer: 'bg-green-100 text-green-800',
    identifier: 'bg-purple-100 text-purple-800', // New color for identifiers
    float: 'bg-emerald-100 text-emerald-800',
    date: 'bg-purple-100 text-purple-800',
    datetime: 'bg-purple-100 text-purple-800',
    boolean: 'bg-yellow-100 text-yellow-800',
    email: 'bg-pink-100 text-pink-800',
    phone: 'bg-indigo-100 text-indigo-800',
    currency: 'bg-emerald-100 text-emerald-800',
    url: 'bg-cyan-100 text-cyan-800',
    json: 'bg-gray-100 text-gray-800',
    custom: 'bg-orange-100 text-orange-800'
  };
  return colors[dataType] || 'bg-gray-100 text-gray-800';
};

export const getConfidenceColor = (confidence: number): string => {
  if (confidence >= 90) return 'text-green-600';
  if (confidence >= 70) return 'text-yellow-600';
  return 'text-red-600';
};

export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

// === HELPER FUNCTIONS FOR PROFILING ===

export const getQualityScoreLevel = (score: number): QualityScoreLevel => {
  if (score >= 90) return 'excellent';
  if (score >= 70) return 'good';
  return 'needs-attention';
};

export const getQualityScoreColor = (score: number): string => {
  if (score >= 90) return 'text-green-600';
  if (score >= 70) return 'text-yellow-600';
  return 'text-red-600';
};

export const formatPercentage = (value: number): string => {
  return `${value.toFixed(1)}%`;
};

export const formatNumber = (num: number): string => {
  return new Intl.NumberFormat().format(num);
};

// FIXED: Added whole_number to numeric data types
export const isNumericDataType = (dataType: string): boolean => {
  return dataType === 'integer' || dataType === 'float' || dataType === 'currency' || dataType === 'whole_number';
};