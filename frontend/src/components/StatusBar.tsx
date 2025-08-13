import React from 'react';
import { Upload, Eye, Settings, CheckCircle, Loader } from 'lucide-react';
import { ProcessingStep } from '../types';

interface StatusBarProps {
  currentStep: ProcessingStep;
  isLoading: boolean;
  error: string | null;
}

const StatusBar: React.FC<StatusBarProps> = ({ currentStep, isLoading, error }) => {
  const steps = [
    {
      key: 'upload' as ProcessingStep,
      title: 'Upload File',
      icon: Upload,
      description: 'Upload your CSV file'
    },
    {
      key: 'preview' as ProcessingStep,
      title: 'Preview & Headers',
      icon: Eye,
      description: 'Review data and confirm headers'
    },
    {
      key: 'schema' as ProcessingStep,
      title: 'Schema Editor',
      icon: Settings,
      description: 'Edit column types and names'
    },
    {
      key: 'profiling' as ProcessingStep,
      title: 'Data Profiling',
      icon: CheckCircle,
      description: 'Analyze data quality'
    },
    {
      key: 'complete' as ProcessingStep,
      title: 'Complete',
      icon: CheckCircle,
      description: 'Analysis finished'
    }
  ];

  const getStepStatus = (stepKey: ProcessingStep) => {
    const stepIndex = steps.findIndex(s => s.key === stepKey);
    const currentIndex = steps.findIndex(s => s.key === currentStep);
    
    if (stepIndex < currentIndex) return 'completed';
    if (stepIndex === currentIndex) return isLoading ? 'loading' : 'current';
    return 'pending';
  };

  const getStepClasses = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-600 text-white border-green-600';
      case 'current':
        return error 
          ? 'bg-red-100 text-red-600 border-red-300'
          : 'bg-blue-600 text-white border-blue-600';
      case 'loading':
        return 'bg-blue-100 text-blue-600 border-blue-300';
      default:
        return 'bg-gray-100 text-gray-400 border-gray-300';
    }
  };

  const getConnectorClasses = (stepKey: ProcessingStep) => {
    const stepIndex = steps.findIndex(s => s.key === stepKey);
    const currentIndex = steps.findIndex(s => s.key === currentStep);
    
    if (stepIndex < currentIndex) {
      return 'bg-green-600';
    }
    return 'bg-gray-300';
  };

  return (
    <div className="mb-8">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between">
          {steps.map((step, index) => {
            const status = getStepStatus(step.key);
            const Icon = step.icon;
            
            return (
              <React.Fragment key={step.key}>
                <div className="flex flex-col items-center">
                  {/* Step Circle */}
                  <div
                    className={`
                      w-12 h-12 rounded-full border-2 flex items-center justify-center
                      transition-all duration-200 relative
                      ${getStepClasses(status)}
                    `}
                  >
                    {status === 'loading' ? (
                      <Loader className="h-5 w-5 animate-spin" />
                    ) : (
                      <Icon className="h-5 w-5" />
                    )}
                    
                    {error && status === 'current' && (
                      <div className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 rounded-full flex items-center justify-center">
                        <span className="text-white text-xs">!</span>
                      </div>
                    )}
                  </div>
                  
                  {/* Step Info */}
                  <div className="mt-2 text-center">
                    <div className={`
                      text-sm font-medium
                      ${status === 'current' && !error ? 'text-blue-600' : 
                        status === 'current' && error ? 'text-red-600' :
                        status === 'completed' ? 'text-green-600' : 'text-gray-500'}
                    `}>
                      {step.title}
                    </div>
                    <div className="text-xs text-gray-500 mt-1 max-w-24">
                      {step.description}
                    </div>
                  </div>
                </div>
                
                {/* Connector Line */}
                {index < steps.length - 1 && (
                  <div className="flex-1 mx-4">
                    <div
                      className={`
                        h-0.5 transition-all duration-300
                        ${getConnectorClasses(step.key)}
                      `}
                    ></div>
                  </div>
                )}
              </React.Fragment>
            );
          })}
        </div>
        
        {/* Progress Description */}
        {isLoading && (
          <div className="mt-4 text-center">
            <div className="text-sm text-gray-600">
              Processing your request...
            </div>
          </div>
        )}
        
        {error && (
          <div className="mt-4 text-center">
            <div className="text-sm text-red-600">
              An error occurred during processing
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default StatusBar;