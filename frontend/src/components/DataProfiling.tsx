import React, { useState } from 'react';
import { ChevronLeft, Play, BarChart3, FileText, Target } from 'lucide-react';
import ProfilingProgressCanvas from './ProfilingProgressCanvas';
import ProfilingResults from './ProfilingResults';
import { FileData, TableSchema, DataProfile } from '../types';

interface DataProfilingProps {
  fileData: FileData;
  schema: TableSchema;
  onComplete: () => void;
  onError: (error: string) => void;
  onBack: () => void;
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;
}

type ProfilingStep = 'intro' | 'profiling' | 'results';

const DataProfiling: React.FC<DataProfilingProps> = ({
  fileData,
  schema,
  onComplete,
  onError,
  onBack,
  isLoading,
  setIsLoading
}) => {
  const [currentStep, setCurrentStep] = useState<ProfilingStep>('intro');
  const [profileData, setProfileData] = useState<DataProfile | null>(null);

  const handleStartProfiling = () => {
    setCurrentStep('profiling');
    setIsLoading(true);
  };

  const handleProfilingComplete = async (success: boolean) => {
    setIsLoading(false);
    if (success) {
      // Load the profile data from the API
      try {
        const response = await fetch(`http://localhost:8000/api/data-profile/${fileData.file_id}`);
        if (!response.ok) {
          throw new Error('Failed to load profile data');
        }
        
        const profileResults: DataProfile = await response.json();
        setProfileData(profileResults);
        setCurrentStep('results');
      } catch (error) {
        const errorMsg = error instanceof Error ? error.message : 'Failed to load profiling results';
        onError(errorMsg);
        setCurrentStep('intro');
      }
    } else {
      onError('Data profiling failed. Please try again.');
      setCurrentStep('intro');
    }
  };

  const handleResultsBack = () => {
    setCurrentStep('intro');
    setProfileData(null);
  };

  const handleResultsContinue = () => {
    // Call the parent onComplete to proceed to next step
    onComplete();
  };

  const renderIntroStep = () => (
    <div className="max-w-4xl mx-auto">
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
                <ChevronLeft className="h-5 w-5 mr-1" />
                Back
              </button>
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Data Profiling & Quality Assessment</h2>
                <p className="text-gray-600 mt-1">
                  Analyze your data quality and generate comprehensive insights
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* File Overview */}
        <div className="p-6 border-b border-gray-200 bg-blue-50">
          <div className="flex items-center mb-4">
            <FileText className="h-6 w-6 text-blue-600 mr-2" />
            <h3 className="text-lg font-semibold text-gray-900">Dataset Overview</h3>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 text-sm">
            <div>
              <span className="font-medium text-gray-700">Filename:</span>
              <span className="ml-2 text-gray-900">{fileData.filename}</span>
            </div>
            <div>
              <span className="font-medium text-gray-700">Columns:</span>
              <span className="ml-2 text-gray-900">{schema.columns.length}</span>
            </div>
            <div>
              <span className="font-medium text-gray-700">Estimated Rows:</span>
              <span className="ml-2 text-gray-900">{schema.row_count.toLocaleString()}</span>
            </div>
            <div>
              <span className="font-medium text-gray-700">Schema Status:</span>
              <span className="ml-2 text-green-600 font-semibold">✓ Confirmed</span>
            </div>
          </div>
        </div>

        {/* What We'll Analyze */}
        <div className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">What We'll Analyze</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0">
                <BarChart3 className="h-8 w-8 text-blue-600" />
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Statistical Analysis</h4>
                <p className="text-sm text-gray-600 mt-1">
                  Min, max, mean, median, quartiles, and distribution analysis for each column
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0">
                <Target className="h-8 w-8 text-green-600" />
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Quality Assessment</h4>
                <p className="text-sm text-gray-600 mt-1">
                  Completeness, validity, consistency, and accuracy scoring
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0">
                <svg className="h-8 w-8 text-purple-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Pattern Detection</h4>
                <p className="text-sm text-gray-600 mt-1">
                  Identify data patterns, outliers, and potential anomalies
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0">
                <svg className="h-8 w-8 text-orange-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Issue Detection</h4>
                <p className="text-sm text-gray-600 mt-1">
                  Automatically identify missing values, duplicates, and format issues
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0">
                <svg className="h-8 w-8 text-red-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Correlation Analysis</h4>
                <p className="text-sm text-gray-600 mt-1">
                  Discover relationships and dependencies between columns
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0">
                <svg className="h-8 w-8 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900">Quality Scoring</h4>
                <p className="text-sm text-gray-600 mt-1">
                  Overall quality score with detailed metrics and recommendations
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Expected Timeline */}
        <div className="p-6 bg-gray-50 border-t">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Expected Analysis Timeline</h3>
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center space-x-6">
              <div className="flex items-center">
                <div className="w-3 h-3 bg-blue-500 rounded-full mr-2"></div>
                <span>Data Loading: ~3s</span>
              </div>
              <div className="flex items-center">
                <div className="w-3 h-3 bg-green-500 rounded-full mr-2"></div>
                <span>Statistical Analysis: ~5s</span>
              </div>
              <div className="flex items-center">
                <div className="w-3 h-3 bg-purple-500 rounded-full mr-2"></div>
                <span>Quality Assessment: ~4s</span>
              </div>
              <div className="flex items-center">
                <div className="w-3 h-3 bg-orange-500 rounded-full mr-2"></div>
                <span>Total: ~30s</span>
              </div>
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="border-t border-gray-200 px-6 py-4">
          <div className="flex justify-between items-center">
            <div className="text-sm text-gray-600">
              Ready to analyze {schema.columns.length} columns and {schema.row_count.toLocaleString()} rows
            </div>
            <div className="flex space-x-3">
              <button
                onClick={onBack}
                className="px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
                disabled={isLoading}
              >
                Back to Schema
              </button>
              <button
                onClick={handleStartProfiling}
                disabled={isLoading}
                className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center"
              >
                <Play className="h-4 w-4 mr-2" />
                Start Data Profiling
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      {currentStep === 'intro' && renderIntroStep()}
      
      {currentStep === 'profiling' && (
        <ProfilingProgressCanvas
          isActive={true}
          onComplete={handleProfilingComplete}
          fileId={fileData.file_id}
        />
      )}
      
      {currentStep === 'results' && profileData && (
        <ProfilingResults
          profileData={profileData}
          fileData={fileData}
          onContinue={handleResultsContinue}
          onBack={handleResultsBack}
        />
      )}
    </div>
  );
};

export default DataProfiling;