import React, { useState } from 'react';
import { 
  Search, 
  Download, 
  ArrowRight, 
  ChevronLeft,
  TrendingUp,
  AlertTriangle,
  CheckCircle,
  Info,
  BarChart3,
  Target,
  Database,
  Eye,
  HelpCircle,
  BookOpen,
  Calculator
} from 'lucide-react';
import { 
  DataProfile, 
  ColumnProfile, 
  FileData,
  getQualityScoreLevel,
  getQualityScoreColor,
  formatNumber,
  formatPercentage,
  isNumericDataType,
  getDataTypeColor
} from '../types';

interface ProfilingResultsProps {
  profileData: DataProfile;
  fileData: FileData;
  onContinue: () => void;
  onBack: () => void;
}

const ProfilingResults: React.FC<ProfilingResultsProps> = ({
  profileData,
  fileData,
  onContinue,
  onBack
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedColumn, setSelectedColumn] = useState<ColumnProfile | null>(null);
  const [showQualityInfo, setShowQualityInfo] = useState(false);

  const filteredColumns = profileData.column_profiles.filter(col =>
    col.column_name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const downloadResults = () => {
    const dataStr = JSON.stringify(profileData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `profiling-results-${profileData.file_id}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-7xl mx-auto">
      <div className="bg-white rounded-lg shadow-md">
        {/* Header */}
        <div className="border-b border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <button
                onClick={onBack}
                className="flex items-center text-gray-600 hover:text-gray-900 transition-colors"
              >
                <ChevronLeft className="h-5 w-5 mr-1" />
                Back
              </button>
              <div>
                <h2 className="text-2xl font-bold text-gray-900">
                  📊 Data Profiling Complete!
                </h2>
                <p className="text-gray-600 mt-1">
                  Comprehensive analysis of {fileData.filename}
                </p>
              </div>
            </div>
            <button
              onClick={() => setShowQualityInfo(!showQualityInfo)}
              className="flex items-center px-4 py-2 text-blue-600 bg-blue-50 rounded-md hover:bg-blue-100 transition-colors"
            >
              <BookOpen className="h-4 w-4 mr-2" />
              Quality Metrics Guide
            </button>
          </div>
        </div>

        {/* Quality Metrics Information Panel */}
        {showQualityInfo && (
          <div className="bg-blue-50 border-b border-blue-200 p-6">
            <div className="max-w-6xl">
              <h3 className="text-lg font-semibold text-blue-900 mb-4 flex items-center">
                <Calculator className="h-5 w-5 mr-2" />
                Data Quality Metrics - Formulas & Definitions
              </h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Completeness */}
                <div className="bg-white rounded-lg p-4 border border-blue-200">
                  <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                    <Database className="h-4 w-4 mr-2 text-green-600" />
                    Completeness Score
                  </h4>
                  <div className="text-sm text-gray-700 space-y-2">
                    <p><strong>Definition:</strong> Percentage of non-missing values</p>
                    <div className="bg-gray-50 p-2 rounded font-mono text-xs">
                      Completeness = (Non-null values / Total values) × 100%
                    </div>
                    <div className="text-xs">
                      <span className="text-green-600">• 90-100%: Excellent</span><br/>
                      <span className="text-yellow-600">• 70-89%: Good</span><br/>
                      <span className="text-red-600">• &lt;70%: Needs Attention</span>
                    </div>
                  </div>
                </div>

                {/* Validity */}
                <div className="bg-white rounded-lg p-4 border border-blue-200">
                  <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                    <CheckCircle className="h-4 w-4 mr-2 text-blue-600" />
                    Validity Score
                  </h4>
                  <div className="text-sm text-gray-700 space-y-2">
                    <p><strong>Definition:</strong> Percentage matching expected format</p>
                    <div className="bg-gray-50 p-2 rounded font-mono text-xs">
                      Validity = (Valid values / Non-null values) × 100%
                    </div>
                    <div className="text-xs">
                      <span className="text-green-600">• 95-100%: Excellent</span><br/>
                      <span className="text-yellow-600">• 85-94%: Good</span><br/>
                      <span className="text-red-600">• &lt;85%: Needs Attention</span>
                    </div>
                  </div>
                </div>

                {/* Consistency */}
                <div className="bg-white rounded-lg p-4 border border-blue-200">
                  <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                    <BarChart3 className="h-4 w-4 mr-2 text-purple-600" />
                    Consistency Score
                  </h4>
                  <div className="text-sm text-gray-700 space-y-2">
                    <p><strong>Definition:</strong> Format uniformity within column</p>
                    <div className="bg-gray-50 p-2 rounded font-mono text-xs">
                      Consistency = 100% - (CV × Penalty_Factor)
                    </div>
                    <div className="text-xs">
                      <span className="text-green-600">• 90-100%: Excellent</span><br/>
                      <span className="text-yellow-600">• 75-89%: Good</span><br/>
                      <span className="text-red-600">• &lt;75%: Needs Attention</span>
                    </div>
                  </div>
                </div>

                {/* Accuracy */}
                <div className="bg-white rounded-lg p-4 border border-blue-200">
                  <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                    <Target className="h-4 w-4 mr-2 text-orange-600" />
                    Accuracy Score
                  </h4>
                  <div className="text-sm text-gray-700 space-y-2">
                    <p><strong>Definition:</strong> Correctness by outlier detection</p>
                    <div className="bg-gray-50 p-2 rounded font-mono text-xs">
                      Accuracy = ((Total - Outliers - Invalid) / Total) × 100%
                    </div>
                    <div className="text-xs">
                      <span className="text-green-600">• 95-100%: Excellent</span><br/>
                      <span className="text-yellow-600">• 85-94%: Good</span><br/>
                      <span className="text-red-600">• &lt;85%: Needs Attention</span>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-4 bg-white rounded-lg p-4 border border-blue-200">
                <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                  <TrendingUp className="h-4 w-4 mr-2 text-indigo-600" />
                  Overall Quality Score
                </h4>
                <div className="text-sm text-gray-700">
                  <p><strong>Weighted Average Formula:</strong></p>
                  <div className="bg-gray-50 p-2 rounded font-mono text-xs mt-2">
                    Overall = (Completeness × 0.30) + (Validity × 0.30) + (Consistency × 0.20) + (Accuracy × 0.20)
                  </div>
                  <div className="mt-2 text-xs grid grid-cols-2 md:grid-cols-4 gap-2">
                    <span>Completeness: 30%</span>
                    <span>Validity: 30%</span>
                    <span>Consistency: 20%</span>
                    <span>Accuracy: 20%</span>
                  </div>
                </div>
              </div>

              <button
                onClick={() => setShowQualityInfo(false)}
                className="mt-4 text-sm text-blue-600 hover:text-blue-800"
              >
                Hide Quality Guide
              </button>
            </div>
          </div>
        )}

        {/* Overview Cards */}
        <div className="p-6 bg-blue-50 border-b border-gray-200">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
            <div className="bg-white rounded-lg p-4 shadow-sm">
              <div className="flex items-center">
                <Database className="h-8 w-8 text-blue-600 mr-3" />
                <div>
                  <div className="text-2xl font-bold text-gray-900">
                    {formatNumber(profileData.total_rows)}
                  </div>
                  <div className="text-sm text-gray-600">Total Rows</div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg p-4 shadow-sm">
              <div className="flex items-center">
                <BarChart3 className="h-8 w-8 text-green-600 mr-3" />
                <div>
                  <div className="text-2xl font-bold text-gray-900">
                    {profileData.total_columns}
                  </div>
                  <div className="text-sm text-gray-600">Columns</div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg p-4 shadow-sm">
              <div className="flex items-center">
                <Target className="h-8 w-8 text-purple-600 mr-3" />
                <div>
                  <div className={`text-2xl font-bold ${getQualityScoreColor(profileData.overall_quality_score)}`}>
                    {formatPercentage(profileData.overall_quality_score)}
                  </div>
                  <div className="text-sm text-gray-600">Overall Quality</div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg p-4 shadow-sm">
              <div className="flex items-center">
                <AlertTriangle className="h-8 w-8 text-orange-600 mr-3" />
                <div>
                  <div className="text-2xl font-bold text-gray-900">
                    {profileData.quality_issues.length}
                  </div>
                  <div className="text-sm text-gray-600">Quality Issues</div>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg p-4 shadow-sm">
              <div className="flex items-center">
                <TrendingUp className="h-8 w-8 text-indigo-600 mr-3" />
                <div>
                  <div className="text-2xl font-bold text-gray-900">
                    {profileData.processing_time_seconds.toFixed(2)}s
                  </div>
                  <div className="text-sm text-gray-600">Processing Time</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Quality Scores Summary with Formulas */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Quality Score Breakdown</h3>
            <button
              onClick={() => setShowQualityInfo(!showQualityInfo)}
              className="flex items-center text-sm text-blue-600 hover:text-blue-800"
            >
              <HelpCircle className="h-4 w-4 mr-1" />
              View Formulas
            </button>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div className="text-center bg-green-50 rounded-lg p-4">
              <div className={`text-3xl font-bold ${getQualityScoreColor(profileData.completeness_score)}`}>
                {formatPercentage(profileData.completeness_score)}
              </div>
              <div className="text-sm text-gray-600 mt-1">Completeness</div>
              <div className="text-xs text-gray-500 mt-1">Non-null / Total</div>
            </div>
            <div className="text-center bg-blue-50 rounded-lg p-4">
              <div className={`text-3xl font-bold ${getQualityScoreColor(profileData.validity_score)}`}>
                {formatPercentage(profileData.validity_score)}
              </div>
              <div className="text-sm text-gray-600 mt-1">Validity</div>
              <div className="text-xs text-gray-500 mt-1">Valid format / Non-null</div>
            </div>
            <div className="text-center bg-purple-50 rounded-lg p-4">
              <div className={`text-3xl font-bold ${getQualityScoreColor(profileData.consistency_score)}`}>
                {formatPercentage(profileData.consistency_score)}
              </div>
              <div className="text-sm text-gray-600 mt-1">Consistency</div>
              <div className="text-xs text-gray-500 mt-1">Format uniformity</div>
            </div>
            <div className="text-center bg-orange-50 rounded-lg p-4">
              <div className={`text-3xl font-bold ${getQualityScoreColor(profileData.accuracy_score)}`}>
                {formatPercentage(profileData.accuracy_score)}
              </div>
              <div className="text-sm text-gray-600 mt-1">Accuracy</div>
              <div className="text-xs text-gray-500 mt-1">Outlier detection</div>
            </div>
          </div>
        </div>

        {/* Search and Controls */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between space-y-4 md:space-y-0">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search columns..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10 pr-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 w-full md:w-80"
              />
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">
                Showing {filteredColumns.length} of {profileData.column_profiles.length} columns
              </span>
              <button
                onClick={downloadResults}
                className="flex items-center px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
              >
                <Download className="h-4 w-4 mr-2" />
                Download Results
              </button>
            </div>
          </div>
        </div>

        {/* Columns Grid */}
        <div className="p-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
            {filteredColumns.map((column) => (
              <ColumnCard
                key={column.column_name}
                column={column}
                onClick={() => setSelectedColumn(column)}
              />
            ))}
          </div>
        </div>

        {/* Actions */}
        <div className="border-t border-gray-200 px-6 py-4">
          <div className="flex justify-between items-center">
            <div className="text-sm text-gray-600">
              Analysis complete for {profileData.column_profiles.length} columns
            </div>
            <div className="flex space-x-3">
              <button
                onClick={onBack}
                className="px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
              >
                Back to Profiling
              </button>
              <button
                onClick={onContinue}
                className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors flex items-center"
              >
                Continue to Step 3
                <ArrowRight className="h-4 w-4 ml-2" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Column Detail Modal */}
      {selectedColumn && (
        <ColumnDetailModal
          column={selectedColumn}
          onClose={() => setSelectedColumn(null)}
        />
      )}
    </div>
  );
};

// Column Card Component (same as before)
const ColumnCard: React.FC<{ column: ColumnProfile; onClick: () => void }> = ({
  column,
  onClick
}) => {
  const isNumeric = isNumericDataType(column.data_type);
  const qualityLevel = getQualityScoreLevel(column.completeness_score);

  return (
    <div
      onClick={onClick}
      className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer hover:border-gray-300"
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-3">
        <div className="flex-1 min-w-0">
          <h3 className="text-lg font-semibold text-gray-900 truncate">
            {column.column_name}
          </h3>
          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getDataTypeColor(column.data_type as any)}`}>
            {column.data_type}
          </span>
        </div>
        <Eye className="h-5 w-5 text-gray-400 flex-shrink-0 ml-2" />
      </div>

      {/* Quality Metrics with Formulas */}
      <div className="grid grid-cols-2 gap-3 text-sm mb-3">
        <div className="bg-green-50 rounded p-2">
          <span className="text-gray-500 text-xs">Completeness:</span>
          <div className={`font-semibold ${getQualityScoreColor(column.completeness_score)}`}>
            {formatPercentage(column.completeness_score)}
          </div>
          <div className="text-xs text-gray-400">
            {column.total_count - column.null_count}/{column.total_count}
          </div>
        </div>
        <div className="bg-blue-50 rounded p-2">
          <span className="text-gray-500 text-xs">Validity:</span>
          <div className={`font-semibold ${getQualityScoreColor(column.validity_score)}`}>
            {formatPercentage(column.validity_score)}
          </div>
          <div className="text-xs text-gray-400">
            Format compliance
          </div>
        </div>
      </div>

      {/* Basic Stats */}
      <div className="grid grid-cols-2 gap-3 text-sm">
        <div>
          <span className="text-gray-500">Unique Count:</span>
          <div className="font-semibold text-gray-900">{formatNumber(column.unique_count)}</div>
        </div>
        <div>
          <span className="text-gray-500">Null Count:</span>
          <div className="font-semibold text-gray-900">{formatNumber(column.null_count)}</div>
        </div>
      </div>

      {/* Numeric Stats */}
      {isNumeric && (column.min_value !== null && column.max_value !== null) && (
        <div className="mt-3 pt-3 border-t border-gray-100">
          <div className="grid grid-cols-2 gap-3 text-sm">
            <div>
              <span className="text-gray-500">Min:</span>
              <div className="font-semibold text-gray-900">{column.min_value?.toFixed(2)}</div>
            </div>
            <div>
              <span className="text-gray-500">Max:</span>
              <div className="font-semibold text-gray-900">{column.max_value?.toFixed(2)}</div>
            </div>
            <div>
              <span className="text-gray-500">Mean:</span>
              <div className="font-semibold text-gray-900">{column.mean_value?.toFixed(2) || 'N/A'}</div>
            </div>
            <div>
              <span className="text-gray-500">Median:</span>
              <div className="font-semibold text-gray-900">{column.median_value?.toFixed(2) || 'N/A'}</div>
            </div>
          </div>
        </div>
      )}

      {/* Sample Values */}
      <div className="mt-3 pt-3 border-t border-gray-100">
        <span className="text-gray-500 text-sm">Sample Values:</span>
        <div className="mt-1 flex flex-wrap gap-1">
          {column.sample_values.slice(0, 3).map((value, index) => (
            <span
              key={index}
              className="inline-block bg-gray-100 px-2 py-0.5 rounded text-xs mr-1 mb-1 max-w-24 truncate"
              title={value?.toString()}
            >
              {value || 'null'}
            </span>
          ))}
          {column.sample_values.length > 3 && (
            <span className="text-xs text-gray-500">
              +{column.sample_values.length - 3} more
            </span>
          )}
        </div>
      </div>

      {/* Quality Indicators */}
      <div className="mt-3 flex items-center justify-between">
        <div className="flex items-center space-x-2">
          {column.completeness_score >= 90 ? (
            <CheckCircle className="h-4 w-4 text-green-500" />
          ) : (
            <AlertTriangle className="h-4 w-4 text-yellow-500" />
          )}
          <span className="text-xs text-gray-600">
            Quality: {getQualityScoreLevel(column.completeness_score)}
          </span>
        </div>
        {column.outliers.length > 0 && (
          <span className="text-xs text-orange-600 bg-orange-100 px-2 py-0.5 rounded">
            {column.outliers.length} outliers
          </span>
        )}
      </div>
    </div>
  );
};

// Enhanced Column Detail Modal with Quality Metrics Explanations
// Column Detail Modal Component
const ColumnDetailModal: React.FC<{ column: ColumnProfile; onClose: () => void }> = ({
  column,
  onClose
}) => {
  const isNumeric = isNumericDataType(column.data_type);
  const isIdentifier = column.data_type === 'identifier';

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        {/* Modal Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div>
            <h2 className="text-xl font-bold text-gray-900">{column.column_name}</h2>
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium mt-1 ${getDataTypeColor(column.data_type as any)}`}>
              {column.data_type}
            </span>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Modal Content */}
        <div className="p-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Basic Statistics */}
            <div className="bg-gray-50 rounded-lg p-4">
              <h3 className="font-semibold text-gray-900 mb-3">Basic Statistics</h3>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600">Total Count:</span>
                  <span className="font-semibold">{formatNumber(column.total_count)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Null Count:</span>
                  <span className="font-semibold">{formatNumber(column.null_count)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Unique Count:</span>
                  <span className="font-semibold">{formatNumber(column.unique_count)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Duplicate Count:</span>
                  <span className="font-semibold">{formatNumber(column.duplicate_count)}</span>
                </div>
              </div>
            </div>

            {/* Quality Scores */}
            <div className="bg-gray-50 rounded-lg p-4">
              <h3 className="font-semibold text-gray-900 mb-3">Quality Scores</h3>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600">Completeness:</span>
                  <span className={`font-semibold ${getQualityScoreColor(column.completeness_score)}`}>
                    {formatPercentage(column.completeness_score)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Validity:</span>
                  <span className={`font-semibold ${getQualityScoreColor(column.validity_score)}`}>
                    {formatPercentage(column.validity_score)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Uniqueness:</span>
                  <span className={`font-semibold ${getQualityScoreColor(column.uniqueness_score)}`}>
                    {formatPercentage(column.uniqueness_score)}
                  </span>
                </div>
              </div>
            </div>

            {/* Identifier Statistics (for identifier columns) */}
            {isIdentifier && (column as any).identifier_stats && (
              <div className="bg-purple-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 mb-3">Identifier Analysis</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Format Consistency:</span>
                    <span className="font-semibold">{((column as any).identifier_stats.format_consistency || 0).toFixed(1)}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Uniqueness:</span>
                    <span className="font-semibold">{((column as any).identifier_stats.uniqueness_percentage || 0).toFixed(1)}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Sample Length:</span>
                    <span className="font-semibold">{(column as any).identifier_stats.sample_length || 'N/A'} characters</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Potential Duplicates:</span>
                    <span className="font-semibold">{(column as any).identifier_stats.potential_duplicates || 0}</span>
                  </div>
                </div>
              </div>
            )}

            {/* Numeric Statistics (only for true numeric columns, not identifiers) */}
            {isNumeric && !isIdentifier && (column.min_value !== null && column.max_value !== null) && (
              <div className="bg-blue-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 mb-3">Numeric Statistics</h3>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Min Value:</span>
                    <span className="font-semibold">{column.min_value?.toFixed(4) || 'N/A'}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Max Value:</span>
                    <span className="font-semibold">{column.max_value?.toFixed(4) || 'N/A'}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Mean:</span>
                    <span className="font-semibold">{column.mean_value?.toFixed(4) || 'N/A'}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Median:</span>
                    <span className="font-semibold">{column.median_value?.toFixed(4) || 'N/A'}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Std Deviation:</span>
                    <span className="font-semibold">{column.std_deviation?.toFixed(4) || 'N/A'}</span>
                  </div>
                </div>
              </div>
            )}

            {/* Message for identifier columns */}
            {isIdentifier && (
              <div className="bg-yellow-50 rounded-lg p-4 border border-yellow-200">
                <h3 className="font-semibold text-yellow-800 mb-2">📋 Identifier Column</h3>
                <p className="text-sm text-yellow-700">
                  This column contains identifier data (IDs, codes, reference numbers). 
                  Statistical measures like mean and standard deviation are not meaningful for identifiers.
                  Focus on uniqueness, format consistency, and duplicate detection instead.
                </p>
              </div>
            )}

            {/* Patterns */}
            {column.common_patterns.length > 0 && (
              <div className="bg-purple-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 mb-3">Common Patterns</h3>
                <div className="flex flex-wrap gap-2">
                  {column.common_patterns.map((pattern, index) => (
                    <span
                      key={index}
                      className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800"
                    >
                      {pattern}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Value Distribution */}
            {Object.keys(column.value_distribution).length > 0 && (
              <div className="bg-green-50 rounded-lg p-4 lg:col-span-2">
                <h3 className="font-semibold text-gray-900 mb-3">
                  {isIdentifier ? 'Top Identifier Values' : 'Top Value Distribution'}
                </h3>
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  {Object.entries(column.value_distribution)
                    .slice(0, 10)
                    .map(([value, count]) => {
                      const percentage = ((count / column.total_count) * 100).toFixed(1);
                      return (
                        <div key={value} className="flex items-center justify-between text-sm">
                          <span className="truncate max-w-xs font-mono" title={value}>{value}</span>
                          <div className="flex items-center space-x-2">
                            <span className="font-semibold">{formatNumber(count)}</span>
                            <span className="text-gray-600">({percentage}%)</span>
                          </div>
                        </div>
                      );
                    })}
                </div>
                {isIdentifier && (
                  <p className="text-xs text-gray-600 mt-2">
                    💡 For identifiers, frequent duplicates may indicate data quality issues.
                  </p>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
export default ProfilingResults;