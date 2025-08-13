import React, { useState } from 'react';
import FileUpload from './components/FileUpload';
import DataPreview from './components/DataPreview';
import SchemaEditor from './components/SchemaEditor';
import DataProfiling from './components/DataProfiling';
import StatusBar from './components/StatusBar';
import { FileData, TableSchema, ProcessingStep } from './types';
import './App.css';

function App() {
  const [currentStep, setCurrentStep] = useState<ProcessingStep>('upload');
  const [fileData, setFileData] = useState<FileData | null>(null);
  const [tableSchema, setTableSchema] = useState<TableSchema | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileUploaded = (data: FileData) => {
    setFileData(data);
    setCurrentStep('preview');
    setError(null);
  };

  const handleHeadersConfirmed = (schema: TableSchema) => {
    setTableSchema(schema);
    setCurrentStep('schema');
    setError(null);
  };

  const handleSchemaFinalized = () => {
    setCurrentStep('profiling');
    setError(null);
  };

  const handleProfilingComplete = () => {
    setCurrentStep('complete');
    setError(null);
  };

  const handleReset = () => {
    setCurrentStep('upload');
    setFileData(null);
    setTableSchema(null);
    setError(null);
  };

  const handleError = (errorMessage: string) => {
    setError(errorMessage);
    setIsLoading(false);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            AI Data Platform
          </h1>
          <p className="text-lg text-gray-600">
            Intelligent CSV ingestion with automated type inference and quality profiling
          </p>
        </div>

        {/* Status Bar */}
        <StatusBar 
          currentStep={currentStep} 
          isLoading={isLoading}
          error={error}
        />

        {/* Main Content */}
        <div className="max-w-6xl mx-auto">
          {error && (
            <div className="mb-6 bg-red-50 border border-red-200 rounded-md p-4">
              <div className="flex">
                <div className="flex-shrink-0">
                  <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                  </svg>
                </div>
                <div className="ml-3">
                  <h3 className="text-sm font-medium text-red-800">
                    Error occurred
                  </h3>
                  <div className="mt-2 text-sm text-red-700">
                    {error}
                  </div>
                  <div className="mt-3">
                    <button
                      onClick={() => setError(null)}
                      className="text-sm bg-red-100 text-red-800 px-3 py-1 rounded-md hover:bg-red-200"
                    >
                      Dismiss
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Step Content */}
          {currentStep === 'upload' && (
            <FileUpload
              onFileUploaded={handleFileUploaded}
              onError={handleError}
              isLoading={isLoading}
              setIsLoading={setIsLoading}
            />
          )}

          {currentStep === 'preview' && fileData && (
            <DataPreview
              fileData={fileData}
              onHeadersConfirmed={handleHeadersConfirmed}
              onError={handleError}
              onBack={handleReset}
              isLoading={isLoading}
              setIsLoading={setIsLoading}
            />
          )}

          {currentStep === 'schema' && tableSchema && fileData && (
            <SchemaEditor
              schema={tableSchema}
              fileData={fileData}
              onSchemaFinalized={handleSchemaFinalized}
              onError={handleError}
              onBack={() => setCurrentStep('preview')}
              isLoading={isLoading}
              setIsLoading={setIsLoading}
            />
          )}

          {currentStep === 'profiling' && tableSchema && fileData && (
            <DataProfiling
              fileData={fileData}
              schema={tableSchema}
              onComplete={handleProfilingComplete}
              onError={handleError}
              onBack={() => setCurrentStep('schema')}
              isLoading={isLoading}
              setIsLoading={setIsLoading}
            />
          )}

          {currentStep === 'complete' && (
            <div className="bg-white rounded-lg shadow-md p-8 text-center">
              <div className="flex justify-center mb-4">
                <svg className="h-16 w-16 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">
                Data Analysis Complete!
              </h2>
              <p className="text-gray-600 mb-6">
                Your CSV has been processed, schema confirmed, and data quality analyzed.
              </p>
              <div className="space-x-4">
                <button
                  onClick={handleReset}
                  className="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 transition-colors"
                >
                  Process Another File
                </button>
                <button
                  className="bg-green-600 text-white px-6 py-2 rounded-md hover:bg-green-700 transition-colors"
                  onClick={() => alert('Step 3: Validation Rules Generation (Coming soon!)')}
                >
                  Continue to Step 3
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="mt-16 text-center text-gray-500 text-sm">
          <p>AI Data Platform - Steps 1 & 2: CSV Ingestion, Schema Validation & Data Profiling</p>
        </div>
      </div>
    </div>
  );
}

export default App;