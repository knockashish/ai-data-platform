import React, { useState, useEffect } from 'react';
import { CheckCircle, Clock, AlertCircle, Loader, Database, BarChart3, Target, TrendingUp, Search, Shield, FileCheck, Zap } from 'lucide-react';

export interface ProfilingStage {
  key: string;
  title: string;
  description: string;
  icon: React.ComponentType<any>;
  completed: boolean;
  active: boolean;
  message?: string;
  estimatedDuration: number; // in seconds
}

interface ProfilingProgressCanvasProps {
  isActive: boolean;
  onComplete: (success: boolean) => void; // Updated: made this required and properly typed
  fileId: string;
}

const ProfilingProgressCanvas: React.FC<ProfilingProgressCanvasProps> = ({
  isActive,
  onComplete,
  fileId
}) => {
  const [stages, setStages] = useState<ProfilingStage[]>([
    {
      key: 'loading',
      title: 'Loading Dataset',
      description: 'Loading complete dataset with validated schema',
      icon: Database,
      completed: false,
      active: false,
      estimatedDuration: 3
    },
    {
      key: 'basic_stats',
      title: 'Basic Statistics',
      description: 'Computing statistical measures for all columns',
      icon: BarChart3,
      completed: false,
      active: false,
      estimatedDuration: 5
    },
    {
      key: 'quality_assessment',
      title: 'Quality Assessment',
      description: 'Evaluating data completeness, validity, and consistency',
      icon: Shield,
      completed: false,
      active: false,
      estimatedDuration: 4
    },
    {
      key: 'pattern_analysis',
      title: 'Pattern Analysis',
      description: 'Identifying data patterns and anomalies',
      icon: Search,
      completed: false,
      active: false,
      estimatedDuration: 3
    },
    {
      key: 'column_profiling',
      title: 'Column Profiling',
      description: 'Creating detailed profiles for each column',
      icon: Target,
      completed: false,
      active: false,
      estimatedDuration: 6
    },
    {
      key: 'correlation_analysis',
      title: 'Correlation Analysis',
      description: 'Analyzing relationships between columns',
      icon: TrendingUp,
      completed: false,
      active: false,
      estimatedDuration: 4
    },
    {
      key: 'issue_detection',
      title: 'Issue Detection',
      description: 'Identifying data quality issues and anomalies',
      icon: AlertCircle,
      completed: false,
      active: false,
      estimatedDuration: 3
    },
    {
      key: 'quality_scoring',
      title: 'Quality Scoring',
      description: 'Computing overall quality scores and metrics',
      icon: FileCheck,
      completed: false,
      active: false,
      estimatedDuration: 2
    },
    {
      key: 'finalizing',
      title: 'Finalizing',
      description: 'Generating comprehensive data profile report',
      icon: Zap,
      completed: false,
      active: false,
      estimatedDuration: 2
    }
  ]);

  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [overallProgress, setOverallProgress] = useState(0);
  const [estimatedTimeRemaining, setEstimatedTimeRemaining] = useState<number | null>(null);
  const [startTime, setStartTime] = useState<Date | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isCompleted, setIsCompleted] = useState(false); // Add this to prevent multiple calls

  // Start profiling when component becomes active
  useEffect(() => {
    if (isActive && !currentJobId && !isCompleted) {
      startProfiling();
    }
  }, [isActive, currentJobId, isCompleted]);

  // Poll for progress updates
  useEffect(() => {
    let interval: NodeJS.Timeout;
    
    if (currentJobId && !isCompleted) {
      interval = setInterval(() => {
        checkProfilingStatus();
      }, 1000); // Check every second
    }

    return () => {
      if (interval) {
        clearInterval(interval);
      }
    };
  }, [currentJobId, isCompleted]);

  const startProfiling = async () => {
    try {
      setStartTime(new Date());
      setErrorMessage(null);
      setIsCompleted(false);
      
      console.log('🚀 Starting profiling for file:', fileId); // Debug log
      
      const response = await fetch(`http://localhost:8000/api/start-profiling/${fileId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          include_correlations: true,
          include_patterns: true,
          include_outliers: true,
          histogram_bins: 20
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data = await response.json();
      console.log('✅ Profiling started, job ID:', data.job_id); // Debug log
      setCurrentJobId(data.job_id);

    } catch (error) {
      console.error('❌ Error starting profiling:', error); // Debug log
      const errorMsg = error instanceof Error ? error.message : 'Failed to start profiling';
      setErrorMessage(errorMsg);
      onComplete(false);
    }
  };

  const checkProfilingStatus = async () => {
    if (!currentJobId || isCompleted) return;

    try {
      const response = await fetch(`http://localhost:8000/api/profiling-status/${currentJobId}`);
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const statusData = await response.json();
      
      console.log('📊 Profiling status:', statusData.status, `${statusData.completion_percentage}%`); // Debug log
      
      // Update stages based on progress
      const updatedStages = stages.map(stage => {
        const progressItem = statusData.progress.find((p: any) => p.stage === stage.key);
        if (progressItem) {
          return {
            ...stage,
            completed: progressItem.completed,
            active: !progressItem.completed && statusData.current_stage === stage.key,
            message: progressItem.message
          };
        }
        return stage;
      });

      setStages(updatedStages);
      setOverallProgress(statusData.completion_percentage);

      // Calculate estimated time remaining
      if (startTime && statusData.completion_percentage > 0) {
        const elapsed = (new Date().getTime() - startTime.getTime()) / 1000;
        const totalEstimated = (elapsed / statusData.completion_percentage) * 100;
        const remaining = Math.max(0, totalEstimated - elapsed);
        setEstimatedTimeRemaining(remaining);
      }

      // Check if completed
      if (statusData.status === 'completed' && !isCompleted) {
        console.log('🎉 Profiling completed successfully!'); // Debug log
        setIsCompleted(true);
        setCurrentJobId(null);
        
        // Small delay to show completion state, then call onComplete
        setTimeout(() => {
          onComplete(true);
        }, 1000);
        
      } else if (statusData.status === 'failed' && !isCompleted) {
        console.error('❌ Profiling failed:', statusData.error_message); // Debug log
        setErrorMessage(statusData.error_message || 'Profiling failed. Please try again.');
        setIsCompleted(true);
        setCurrentJobId(null);
        onComplete(false);
      }

    } catch (error) {
      console.error('Error checking profiling status:', error);
      // Don't immediately fail on status check errors - might be temporary
      // Only fail after multiple consecutive errors (you could implement retry logic here)
    }
  };

  const formatTime = (seconds: number): string => {
    if (seconds < 60) {
      return `${Math.round(seconds)}s`;
    } else {
      const minutes = Math.floor(seconds / 60);
      const remainingSeconds = Math.round(seconds % 60);
      return `${minutes}m ${remainingSeconds}s`;
    }
  };

  const getStageIcon = (stage: ProfilingStage) => {
    const IconComponent = stage.icon;
    
    if (errorMessage) {
      return <AlertCircle className="h-6 w-6 text-red-500" />;
    } else if (stage.completed) {
      return <CheckCircle className="h-6 w-6 text-green-500" />;
    } else if (stage.active) {
      return <Loader className="h-6 w-6 text-blue-500 animate-spin" />;
    } else {
      return <IconComponent className="h-6 w-6 text-gray-400" />;
    }
  };

  const getStageCardClasses = (stage: ProfilingStage): string => {
    if (errorMessage) {
      return 'bg-red-50 border-red-200';
    } else if (stage.completed) {
      return 'bg-green-50 border-green-200';
    } else if (stage.active) {
      return 'bg-blue-50 border-blue-200 ring-2 ring-blue-400';
    } else {
      return 'bg-gray-50 border-gray-200';
    }
  };

  if (!isActive) {
    return null;
  }

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-600 to-purple-600 text-white p-6">
          <h2 className="text-2xl font-bold mb-2">
            {isCompleted && !errorMessage ? 'Data Profiling Complete!' : 'Data Profiling in Progress'}
          </h2>
          <p className="text-blue-100">
            {isCompleted && !errorMessage 
              ? 'Your data has been successfully analyzed and profiled'
              : 'Analyzing your data to generate comprehensive quality insights'
            }
          </p>
          
          {/* Overall Progress Bar */}
          <div className="mt-4">
            <div className="flex justify-between items-center mb-2">
              <span className="text-sm font-medium">Overall Progress</span>
              <span className="text-sm font-medium">{Math.round(overallProgress)}%</span>
            </div>
            <div className="w-full bg-blue-200 rounded-full h-3">
              <div
                className={`h-3 rounded-full transition-all duration-500 ease-out ${
                  isCompleted && !errorMessage ? 'bg-green-300' : 'bg-white'
                }`}
                style={{ width: `${overallProgress}%` }}
              ></div>
            </div>
            {estimatedTimeRemaining !== null && !isCompleted && (
              <div className="mt-2 text-sm text-blue-100">
                Estimated time remaining: {formatTime(estimatedTimeRemaining)}
              </div>
            )}
            {isCompleted && !errorMessage && (
              <div className="mt-2 text-sm text-green-100">
                ✅ Analysis complete! Loading results...
              </div>
            )}
          </div>
        </div>

        {/* Error Message */}
        {errorMessage && (
          <div className="bg-red-50 border-l-4 border-red-400 p-4">
            <div className="flex">
              <AlertCircle className="h-5 w-5 text-red-400" />
              <div className="ml-3">
                <p className="text-sm text-red-700">{errorMessage}</p>
                <button
                  onClick={() => {
                    setErrorMessage(null);
                    setIsCompleted(false);
                    setCurrentJobId(null);
                    startProfiling();
                  }}
                  className="mt-2 text-sm bg-red-100 text-red-800 px-3 py-1 rounded-md hover:bg-red-200 transition-colors"
                >
                  Retry Profiling
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Progress Canvas */}
        <div className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {stages.map((stage, index) => (
              <div
                key={stage.key}
                className={`p-4 rounded-lg border-2 transition-all duration-300 ${getStageCardClasses(stage)}`}
              >
                <div className="flex items-start space-x-3">
                  <div className="flex-shrink-0 mt-1">
                    {getStageIcon(stage)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <h3 className="text-sm font-semibold text-gray-900 truncate">
                        {stage.title}
                      </h3>
                      <span className="text-xs text-gray-500 ml-2">
                        {index + 1}/9
                      </span>
                    </div>
                    <p className="text-xs text-gray-600 mt-1 line-clamp-2">
                      {stage.description}
                    </p>
                    
                    {/* Stage Status */}
                    <div className="mt-2 flex items-center justify-between">
                      <div className="flex items-center space-x-1">
                        {stage.completed && (
                          <span className="text-xs text-green-600 font-medium">
                            ✓ Completed
                          </span>
                        )}
                        {stage.active && (
                          <span className="text-xs text-blue-600 font-medium">
                            🔄 Processing...
                          </span>
                        )}
                        {!stage.completed && !stage.active && (
                          <span className="text-xs text-gray-500">
                            ⏳ Pending
                          </span>
                        )}
                      </div>
                      
                      {!stage.completed && !isCompleted && (
                        <div className="flex items-center text-xs text-gray-500">
                          <Clock className="h-3 w-3 mr-1" />
                          ~{stage.estimatedDuration}s
                        </div>
                      )}
                    </div>
                    
                    {/* Progress Message */}
                    {stage.message && (
                      <div className="mt-2 text-xs text-blue-600 bg-blue-100 rounded px-2 py-1">
                        {stage.message}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Footer with Summary */}
        <div className="bg-gray-50 px-6 py-4 border-t">
          <div className="flex items-center justify-between text-sm text-gray-600">
            <div>
              {stages.filter(s => s.completed).length} of {stages.length} stages completed
            </div>
            <div className="flex items-center space-x-4">
              {startTime && (
                <div>
                  Elapsed: {formatTime((new Date().getTime() - startTime.getTime()) / 1000)}
                </div>
              )}
              <div className="flex items-center">
                <div className={`w-2 h-2 rounded-full mr-2 ${
                  isCompleted && !errorMessage ? 'bg-green-500' : 'bg-blue-500'
                }`}></div>
                {isCompleted && !errorMessage ? 'Profiling complete!' : 'Profiling your data...'}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProfilingProgressCanvas;