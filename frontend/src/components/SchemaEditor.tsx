import React, { useState } from 'react';
import { 
  TableSchema, 
  FileData, 
  UserSchema, 
  UserColumnEdit, 
  DataType,
  DATA_TYPE_OPTIONS,
  getDataTypeColor,
  getConfidenceColor
} from '../types';
import { finalizeSchema } from '../services/api';

interface SchemaEditorProps {
  schema: TableSchema;
  fileData: FileData;
  onSchemaFinalized: () => void;
  onError: (error: string) => void;
  onBack: () => void;
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;
}

const SchemaEditor: React.FC<SchemaEditorProps> = ({
  schema,
  fileData,
  onSchemaFinalized,
  onError,
  onBack,
  isLoading,
  setIsLoading
}) => {
  const [editedColumns, setEditedColumns] = useState<UserColumnEdit[]>(
    schema.columns.map(col => ({
      name: col.name,
      data_type: col.data_type,
      description: col.description || ''
    }))
  );
  const [editingColumn, setEditingColumn] = useState<number | null>(null);
  const [hasChanges, setHasChanges] = useState(false);

  const handleColumnEdit = (index: number, field: keyof UserColumnEdit, value: string) => {
    const updated = [...editedColumns];
    updated[index] = { ...updated[index], [field]: value };
    setEditedColumns(updated);
    setHasChanges(true);
  };

  const resetColumn = (index: number) => {
    const updated = [...editedColumns];
    const originalColumn = schema.columns[index];
    updated[index] = {
      name: originalColumn.name,
      data_type: originalColumn.data_type,
      description: originalColumn.description || ''
    };
    setEditedColumns(updated);
    setHasChanges(true);
  };

  const resetAllColumns = () => {
    setEditedColumns(
      schema.columns.map(col => ({
        name: col.name,
        data_type: col.data_type,
        description: col.description || ''
      }))
    );
    setHasChanges(false);
  };

  const handleFinalizeSchema = async () => {
    try {
      setIsLoading(true);
      
      const userSchema: UserSchema = {
        columns: editedColumns
      };
      
      await finalizeSchema(fileData.file_id, userSchema);
      onSchemaFinalized();
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to finalize schema';
      onError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  };

  const validateColumnName = (name: string, index: number): string | null => {
    if (!name.trim()) {
      return 'Column name cannot be empty';
    }
    
    const duplicateIndex = editedColumns.findIndex((col, i) => 
      i !== index && col.name.toLowerCase() === name.toLowerCase()
    );
    
    if (duplicateIndex !== -1) {
      return 'Column name must be unique';
    }
    
    return null;
  };

  const isValidSchema = (): boolean => {
    return editedColumns.every((col, index) => {
      return col.name.trim() && !validateColumnName(col.name, index);
    });
  };

  const getColumnStatus = (originalCol: any, editedCol: UserColumnEdit) => {
    if (originalCol.sample_values.length === 0) {
      return { type: 'empty', label: 'Empty', className: 'bg-gray-100 text-gray-600' };
    } else if (originalCol.confidence_score >= 85) {
      return { type: 'high', label: 'High Confidence', className: 'bg-green-100 text-green-700' };
    } else if (originalCol.confidence_score >= 70) {
      return { type: 'medium', label: 'Medium Confidence', className: 'bg-yellow-100 text-yellow-700' };
    } else {
      return { type: 'low', label: 'Needs Review', className: 'bg-red-100 text-red-700' };
    }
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
                <h2 className="text-2xl font-bold text-gray-900">Schema Editor</h2>
                <p className="text-gray-600 mt-1">
                  Review and edit the AI-inferred column schema
                </p>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              {hasChanges && (
                <button
                  onClick={resetAllColumns}
                  className="flex items-center px-3 py-2 text-gray-600 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
                  disabled={isLoading}
                >
                  <svg className="h-4 w-4 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                  </svg>
                  Reset All
                </button>
              )}
            </div>
          </div>
        </div>

        {/* AI Analysis Summary */}
        <div className="p-6 border-b border-gray-200 bg-blue-50">
          <div className="flex items-center mb-3">
            <svg className="h-6 w-6 text-blue-600 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
            <h3 className="text-lg font-semibold text-gray-900">AI Analysis Summary</h3>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4 text-sm">
            <div>
              <span className="font-medium text-gray-700">Total Columns:</span>
              <span className="ml-2 text-gray-900">{schema.columns.length}</span>
            </div>
            <div>
              <span className="font-medium text-gray-700">Estimated Rows:</span>
              <span className="ml-2 text-gray-900">{schema.row_count.toLocaleString()}</span>
            </div>
            <div>
              <span className="font-medium text-gray-700">High Confidence:</span>
              <span className="ml-2 text-gray-900">
                {schema.columns.filter(col => col.confidence_score >= 85).length}
              </span>
            </div>
            <div>
              <span className="font-medium text-gray-700">Empty Columns:</span>
              <span className="ml-2 text-gray-900">
                {schema.columns.filter(col => col.sample_values.length === 0).length}
              </span>
            </div>
            <div>
              <span className="font-medium text-gray-700">Needs Review:</span>
              <span className="ml-2 text-gray-900">
                {schema.columns.filter(col => col.confidence_score < 70).length}
              </span>
            </div>
          </div>
        </div>

        {/* Schema Table */}
        <div className="p-6">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    #
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Column Name
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Data Type
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Sample Values
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Description
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {editedColumns.map((editedCol, index) => {
                  const originalCol = schema.columns[index];
                  const isEditing = editingColumn === index;
                  const nameError = validateColumnName(editedCol.name, index);
                  const hasChanged = 
                    editedCol.name !== originalCol.name ||
                    editedCol.data_type !== originalCol.data_type ||
                    editedCol.description !== (originalCol.description || '');
                  
                  const columnStatus = getColumnStatus(originalCol, editedCol);

                  return (
                    <tr key={index} className={hasChanged ? 'bg-yellow-50' : ''}>
                      {/* Column Number */}
                      <td className="px-4 py-4 whitespace-nowrap">
                        <div className="flex items-center">
                          <span className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-gray-100 text-gray-700 text-sm font-medium">
                            {index + 1}
                          </span>
                        </div>
                      </td>

                      {/* Column Name */}
                      <td className="px-4 py-4">
                        {isEditing ? (
                          <div>
                            <input
                              type="text"
                              value={editedCol.name}
                              onChange={(e) => handleColumnEdit(index, 'name', e.target.value)}
                              className={`w-full px-2 py-1 border rounded focus:outline-none focus:ring-2 focus:ring-blue-500 ${
                                nameError ? 'border-red-300' : 'border-gray-300'
                              }`}
                              autoFocus
                            />
                            {nameError && (
                              <p className="text-xs text-red-600 mt-1">{nameError}</p>
                            )}
                          </div>
                        ) : (
                          <div className="flex items-center">
                            <span className="font-medium text-gray-900">{editedCol.name}</span>
                            {hasChanged && (
                              <span className="ml-2 text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded">
                                Modified
                              </span>
                            )}
                          </div>
                        )}
                      </td>

                      {/* Data Type */}
                      <td className="px-4 py-4">
                        {isEditing ? (
                          <select
                            value={editedCol.data_type}
                            onChange={(e) => handleColumnEdit(index, 'data_type', e.target.value)}
                            className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                          >
                            {DATA_TYPE_OPTIONS.map((option) => (
                              <option key={option.value} value={option.value}>
                                {option.label} - {option.description}
                              </option>
                            ))}
                          </select>
                        ) : (
                          <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getDataTypeColor(editedCol.data_type)}`}>
                            {editedCol.data_type}
                          </span>
                        )}
                      </td>

                      {/* Status (replaces AI Confidence) */}
                      <td className="px-4 py-4">
                        <div className="flex flex-col space-y-1">
                          <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${columnStatus.className}`}>
                            {columnStatus.label}
                          </span>
                          <span className={`text-xs font-medium ${getConfidenceColor(originalCol.confidence_score)}`}>
                            {originalCol.confidence_score.toFixed(0)}%
                          </span>
                        </div>
                      </td>

                      {/* Sample Values */}
                      <td className="px-4 py-4">
                        <div className="text-sm text-gray-600 max-w-48">
                          {originalCol.sample_values.length > 0 ? (
                            <>
                              {originalCol.sample_values.slice(0, 3).map((value, i) => (
                                <span key={i} className="inline-block bg-gray-100 px-2 py-1 rounded text-xs mr-1 mb-1 max-w-16 truncate">
                                  {value?.toString() || 'null'}
                                </span>
                              ))}
                              {originalCol.sample_values.length > 3 && (
                                <span className="text-xs text-gray-400">+{originalCol.sample_values.length - 3} more</span>
                              )}
                            </>
                          ) : (
                            <span className="text-xs text-gray-400 italic">No data</span>
                          )}
                        </div>
                      </td>

                      {/* Description */}
                      <td className="px-4 py-4">
                        {isEditing ? (
                          <input
                            type="text"
                            value={editedCol.description}
                            onChange={(e) => handleColumnEdit(index, 'description', e.target.value)}
                            placeholder="Optional description"
                            className="w-full px-2 py-1 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                          />
                        ) : (
                          <span className="text-sm text-gray-600">
                            {editedCol.description || 
                              <span className="italic text-gray-400">No description</span>
                            }
                          </span>
                        )}
                      </td>

                      {/* Actions */}
                      <td className="px-4 py-4">
                        <div className="flex items-center space-x-2">
                          {isEditing ? (
                            <>
                              <button
                                onClick={() => setEditingColumn(null)}
                                disabled={!!nameError}
                                className="flex items-center px-2 py-1 text-xs bg-green-100 text-green-700 rounded hover:bg-green-200 disabled:opacity-50 disabled:cursor-not-allowed"
                              >
                                <svg className="h-3 w-3 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                                </svg>
                                Save
                              </button>
                              <button
                                onClick={() => resetColumn(index)}
                                className="flex items-center px-2 py-1 text-xs bg-gray-100 text-gray-700 rounded hover:bg-gray-200"
                              >
                                <svg className="h-3 w-3 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                                </svg>
                                Reset
                              </button>
                            </>
                          ) : (
                            <button
                              onClick={() => setEditingColumn(index)}
                              className="flex items-center px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded hover:bg-blue-200"
                              disabled={isLoading}
                            >
                              <svg className="h-3 w-3 mr-1" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                              </svg>
                              Edit
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Actions */}
        <div className="border-t border-gray-200 px-6 py-4">
          <div className="flex justify-between items-center">
            <div className="text-sm text-gray-600">
              {hasChanges ? (
                <span className="text-yellow-600 font-medium">You have unsaved changes</span>
              ) : (
                <span>Schema ready for finalization</span>
              )}
            </div>
            <div className="flex space-x-3">
              <button
                onClick={onBack}
                className="px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
                disabled={isLoading}
              >
                Back to Preview
              </button>
              <button
                onClick={handleFinalizeSchema}
                disabled={isLoading || !isValidSchema() || editingColumn !== null}
                className="px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center"
              >
                {isLoading ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Finalizing Schema...
                  </>
                ) : (
                  <>
                    <svg className="h-4 w-4 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                    </svg>
                    Finalize Schema
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SchemaEditor;
