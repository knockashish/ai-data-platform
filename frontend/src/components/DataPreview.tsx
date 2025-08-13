import React, { useState } from 'react';
import { FileData, HeaderConfig, TableSchema, formatFileSize } from '../types';
import { confirmHeaders } from '../services/api';

interface DataPreviewProps {
  fileData: FileData;
  onHeadersConfirmed: (schema: TableSchema) => void;
  onError: (error: string) => void;
  onBack: () => void;
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;
}

const DataPreview: React.FC<DataPreviewProps> = ({
  fileData,
  onHeadersConfirmed,
  onError,
  onBack,
  isLoading,
  setIsLoading
}) => {
  const [headerConfig, setHeaderConfig] = useState<HeaderConfig>({
    has_headers: fileData.detected_header,
    header_row: 0,
    skip_rows: 0
  });

  const handleConfirmHeaders = async () => {
    try {
      setIsLoading(true);
      const response = await confirmHeaders(fileData.file_id, headerConfig);
      onHeadersConfirmed(response.schema);
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to confirm headers';
      onError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const getConfidenceColor = (confidence: number): string => {
    if (confidence >= 85) return 'text-green-600 bg-green-50';
    if (confidence >= 70) return 'text-yellow-600 bg-yellow-50';
    return 'text-red-600 bg-red-50';
  };

  const getConfidenceIcon = (confidence: number) => {
    if (confidence >= 85) {
      return (
        <svg className="h-4 w-4" fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
        </svg>
      );
    }
    return (
      <svg className="h-4 w-4" fill="currentColor" viewBox="0 0 20 20">
        <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
      </svg>
    );
  };

  return (
    <div className="max-w-6xl mx-auto">
      <div className="bg-white rounded-lg shadow-md">
        {/* Header */}
        <div className="border-b border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <button
                onClick={onBack}
                className="flex items-center text-gray-600 hover:text-gray-900 transition-colors"
                disabled={isLoading}
              >
                <svg className="h-5 w-5 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                </svg>
                Back
              </button>
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Data Preview</h2>
                <p className="text-gray-600 mt-1">
                  Review your data and confirm header configuration
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* File Info */}
        <div className="p-6 border-b border-gray-200">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-gray-50 rounded-lg p-4">
              <div className="text-sm font-medium text-gray-500">Filename</div>
              <div className="text-lg font-semibold text-gray-900 truncate">
                {fileData.filename}
              </div>
            </div>
            <div className="bg-gray-50 rounded-lg p-4">
              <div className="text-sm font-medium text-gray-500">File Size</div>
              <div className="text-lg font-semibold text-gray-900">
                {formatFileSize(fileData.size)}
              </div>
            </div>
            <div className="bg-gray-50 rounded-lg p-4">
              <div className="text-sm font-medium text-gray-500">Encoding</div>
              <div className="text-lg font-semibold text-gray-900">
                {fileData.encoding.toUpperCase()}
              </div>
            </div>
            <div className="bg-gray-50 rounded-lg p-4">
              <div className="text-sm font-medium text-gray-500">Delimiter</div>
              <div className="text-lg font-semibold text-gray-900">
                {fileData.delimiter === ',' ? 'Comma (,)' : 
                 fileData.delimiter === ';' ? 'Semicolon (;)' : 
                 fileData.delimiter === '\t' ? 'Tab' : fileData.delimiter}
              </div>
            </div>
          </div>
        </div>

        {/* AI Header Detection */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center mb-4">
            <svg className="h-6 w-6 text-blue-600 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
            <h3 className="text-lg font-semibold text-gray-900">AI Header Detection</h3>
          </div>
          
          <div className={`inline-flex items-center px-3 py-2 rounded-lg text-sm font-medium ${getConfidenceColor(fileData.header_confidence)}`}>
            {getConfidenceIcon(fileData.header_confidence)}
            <span className="ml-2">
              {fileData.detected_header 
                ? `Headers detected with ${fileData.header_confidence.toFixed(0)}% confidence`
                : `No headers detected (${fileData.header_confidence.toFixed(0)}% confidence)`
              }
            </span>
          </div>

          {/* Header Configuration */}
          <div className="mt-6 space-y-4">
            <h4 className="text-md font-medium text-gray-900">Header Configuration</h4>
            
            <div className="space-y-3">
              <div>
                <label className="text-sm font-medium text-gray-700">
                  Does the first row contain column headers?
                </label>
                <div className="mt-2 space-y-2">
                  <label className="flex items-center">
                    <input
                      type="radio"
                      checked={headerConfig.has_headers}
                      onChange={() => setHeaderConfig({...headerConfig, has_headers: true})}
                      className="mr-2"
                      disabled={isLoading}
                    />
                    <span className="text-sm text-gray-700">Yes, first row has headers</span>
                  </label>
                  <label className="flex items-center">
                    <input
                      type="radio"
                      checked={!headerConfig.has_headers}
                      onChange={() => setHeaderConfig({...headerConfig, has_headers: false})}
                      className="mr-2"
                      disabled={isLoading}
                    />
                    <span className="text-sm text-gray-700">No, first row is data</span>
                  </label>
                </div>
              </div>

              {headerConfig.has_headers && (
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Header Row (0-indexed)
                    </label>
                    <input
                      type="number"
                      min="0"
                      max="10"
                      value={headerConfig.header_row}
                      onChange={(e) => setHeaderConfig({
                        ...headerConfig, 
                        header_row: parseInt(e.target.value) || 0
                      })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      disabled={isLoading}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Skip Rows
                    </label>
                    <input
                      type="number"
                      min="0"
                      max="10"
                      value={headerConfig.skip_rows}
                      onChange={(e) => setHeaderConfig({
                        ...headerConfig, 
                        skip_rows: parseInt(e.target.value) || 0
                      })}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      disabled={isLoading}
                    />
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Data Preview Table */}
        <div className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">
            Data Preview (First 10 rows)
          </h3>
          
          <div className="overflow-x-auto border border-gray-200 rounded-lg">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Row
                  </th>
                  {fileData.preview[0]?.map((_, colIndex) => (
                    <th key={colIndex} className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Col {colIndex + 1}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {fileData.preview.slice(0, 10).map((row, rowIndex) => (
                  <tr key={rowIndex} className={
                    headerConfig.has_headers && rowIndex === headerConfig.header_row 
                      ? 'bg-blue-50 border-l-4 border-blue-400' 
                      : rowIndex % 2 === 0 ? 'bg-white' : 'bg-gray-50'
                  }>
                    <td className="px-4 py-2 text-sm font-medium text-gray-900">
                      {rowIndex}
                      {headerConfig.has_headers && rowIndex === headerConfig.header_row && (
                        <span className="ml-2 text-xs text-blue-600 font-semibold">HEADER</span>
                      )}
                    </td>
                    {row.map((cell, cellIndex) => (
                      <td key={cellIndex} className="px-4 py-2 text-sm text-gray-700 max-w-32 truncate">
                        {cell || <span className="text-gray-400 italic">empty</span>}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          
          {fileData.preview.length > 10 && (
            <p className="mt-2 text-sm text-gray-500">
              Showing first 10 rows of {fileData.preview.length} total preview rows
            </p>
          )}
        </div>

        {/* Actions */}
        <div className="border-t border-gray-200 px-6 py-4">
          <div className="flex justify-between">
            <button
              onClick={onBack}
              className="px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
              disabled={isLoading}
            >
              Upload Different File
            </button>
            <button
              onClick={handleConfirmHeaders}
              disabled={isLoading}
              className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center"
            >
              {isLoading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Processing...
                </>
              ) : (
                'Confirm & Continue'
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DataPreview;
