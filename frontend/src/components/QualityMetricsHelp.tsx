// src/components/QualityMetricsHelp.tsx
import React, { useState } from 'react';
import { 
  HelpCircle, 
  X, 
  Database, 
  CheckCircle, 
  BarChart3, 
  Target, 
  TrendingUp,
  Calculator,
  BookOpen,
  ChevronDown,
  ChevronRight
} from 'lucide-react';

interface QualityMetricsHelpProps {
  isOpen: boolean;
  onClose: () => void;
}

const QualityMetricsHelp: React.FC<QualityMetricsHelpProps> = ({
  isOpen,
  onClose
}) => {
  const [expandedSection, setExpandedSection] = useState<string | null>('completeness');

  if (!isOpen) return null;

  const toggleSection = (section: string) => {
    setExpandedSection(expandedSection === section ? null : section);
  };

  const metricsData = [
    {
      id: 'completeness',
      title: 'Completeness Score',
      icon: Database,
      color: 'green',
      definition: 'Measures the percentage of non-missing values in a column.',
      formula: 'Completeness = (Non-null values / Total values) × 100%',
      calculation: `
        Column: Email
        Total rows: 1,000
        Null/empty values: 150
        Non-null values: 850
        
        Completeness = (850 / 1,000) × 100% = 85.0%
      `,
      interpretation: [
        { range: '90-100%', level: 'Excellent', description: 'High data availability', color: 'text-green-600' },
        { range: '70-89%', level: 'Good', description: 'Acceptable missing data levels', color: 'text-yellow-600' },
        { range: '50-69%', level: 'Needs Attention', description: 'Significant data gaps', color: 'text-orange-600' },
        { range: '0-49%', level: 'Poor', description: 'Major data collection issues', color: 'text-red-600' }
      ],
      businessImpact: [
        'Biased analysis results',
        'Reduced statistical power',
        'Incomplete customer profiles',
        'Poor decision making'
      ]
    },
    {
      id: 'validity',
      title: 'Validity Score',
      icon: CheckCircle,
      color: 'blue',
      definition: 'Measures the percentage of values that conform to expected data type and format rules.',
      formula: 'Validity = (Valid values / Non-null values) × 100%',
      calculation: `
        Column: Phone Number (type: phone)
        Non-null values: 900
        Values matching phone pattern: 850
        Invalid formats: 50
        
        Validity = (850 / 900) × 100% = 94.4%
      `,
      interpretation: [
        { range: '95-100%', level: 'Excellent', description: 'Data follows standards perfectly', color: 'text-green-600' },
        { range: '85-94%', level: 'Good', description: 'Minor format inconsistencies', color: 'text-yellow-600' },
        { range: '70-84%', level: 'Needs Attention', description: 'Format standardization required', color: 'text-orange-600' },
        { range: '0-69%', level: 'Poor', description: 'Major data entry issues', color: 'text-red-600' }
      ],
      businessImpact: [
        'Processing errors in automated systems',
        'Failed data integrations',
        'Incorrect analytics results',
        'Poor user experience'
      ],
      validationExamples: [
        { type: 'Email', valid: 'user@example.com', invalid: 'plainaddress' },
        { type: 'Phone', valid: '+1-555-123-4567', invalid: '123' },
        { type: 'Whole Number', valid: '123', invalid: '123.45' },
        { type: 'Date', valid: '2023-12-25', invalid: '25th Dec 2023' }
      ]
    },
    {
      id: 'consistency',
      title: 'Consistency Score',
      icon: BarChart3,
      color: 'purple',
      definition: 'Measures format uniformity and pattern consistency within a column.',
      formula: 'Consistency = 100% - (Coefficient_of_Variation × Penalty_Factor)',
      calculation: `
        Column: Product_Code (type: string)
        Values: ["PRD001", "PRD002", "PRODUCT003", "P-004"]
        Lengths: [6, 6, 10, 5]
        Mean length: 6.75, Std deviation: 2.06
        CV = 2.06 / 6.75 = 0.305
        
        Consistency = 100 - (0.305 × 50) = 84.7%
      `,
      interpretation: [
        { range: '90-100%', level: 'Excellent', description: 'Highly standardized format', color: 'text-green-600' },
        { range: '75-89%', level: 'Good', description: 'Minor format variations', color: 'text-yellow-600' },
        { range: '60-74%', level: 'Needs Attention', description: 'Standardization recommended', color: 'text-orange-600' },
        { range: '0-59%', level: 'Poor', description: 'Major format inconsistencies', color: 'text-red-600' }
      ],
      businessImpact: [
        'Difficult data processing',
        'Inconsistent user interfaces',
        'Complex data cleaning requirements',
        'Poor data integration'
      ],
      consistencyChecks: [
        { type: 'String/Text', check: 'Length uniformity and case consistency' },
        { type: 'Phone Numbers', check: 'Format patterns (e.g., (XXX) XXX-XXXX vs XXX-XXX-XXXX)' },
        { type: 'Numeric', check: 'Range and distribution analysis' },
        { type: 'Dates', check: 'Format consistency (YYYY-MM-DD vs MM/DD/YYYY)' }
      ]
    },
    {
      id: 'accuracy',
      title: 'Accuracy Score',
      icon: Target,
      color: 'orange',
      definition: 'Measures data correctness by identifying outliers and anomalous values.',
      formula: 'Accuracy = ((Total_values - Outlier_values - Invalid_values) / Total_values) × 100%',
      calculation: `
        Column: Salary (type: whole_number)
        Values: [45000, 48000, 52000, 47000, 450000, 49000, 51000]
        Q1 = 47000, Q3 = 52000, IQR = 5000
        Lower_bound = 47000 - (1.5 × 5000) = 39500
        Upper_bound = 52000 + (1.5 × 5000) = 59500
        
        Outliers: [450000] (1 outlier)
        Accuracy = ((7 - 1 - 0) / 7) × 100% = 85.7%
      `,
      interpretation: [
        { range: '95-100%', level: 'Excellent', description: 'Highly accurate data', color: 'text-green-600' },
        { range: '85-94%', level: 'Good', description: 'Few anomalies detected', color: 'text-yellow-600' },
        { range: '70-84%', level: 'Needs Attention', description: 'Multiple outliers present', color: 'text-orange-600' },
        { range: '0-69%', level: 'Poor', description: 'Significant data quality issues', color: 'text-red-600' }
      ],
      businessImpact: [
        'Skewed statistical analysis',
        'Incorrect business insights',
        'Poor predictive model performance',
        'Unreliable reporting'
      ],
      outlierDetection: {
        method: 'Interquartile Range (IQR)',
        steps: [
          'Calculate Q1 (25th percentile) and Q3 (75th percentile)',
          'Compute IQR = Q3 - Q1',
          'Set bounds: Lower = Q1 - (1.5 × IQR), Upper = Q3 + (1.5 × IQR)',
          'Identify values outside bounds as outliers'
        ]
      }
    },
    {
      id: 'overall',
      title: 'Overall Quality Score',
      icon: TrendingUp,
      color: 'indigo',
      definition: 'Weighted average of all quality dimensions providing a comprehensive quality assessment.',
      formula: 'Overall = (Completeness × 0.30) + (Validity × 0.30) + (Consistency × 0.20) + (Accuracy × 0.20)',
      calculation: `
        Column Quality Scores:
        - Completeness: 85.0% (weight: 30%)
        - Validity: 94.4% (weight: 30%)
        - Consistency: 84.7% (weight: 20%)
        - Accuracy: 85.7% (weight: 20%)
        
        Overall = (85.0 × 0.30) + (94.4 × 0.30) + (84.7 × 0.20) + (85.7 × 0.20)
                = 25.5 + 28.32 + 16.94 + 17.14 = 87.9%
      `,
      interpretation: [
        { range: '90-100%', level: 'Excellent', description: 'Production ready', color: 'text-green-600' },
        { range: '75-89%', level: 'Good', description: 'Minor improvements needed', color: 'text-yellow-600' },
        { range: '60-74%', level: 'Needs Attention', description: 'Quality issues present', color: 'text-orange-600' },
        { range: '0-59%', level: 'Poor', description: 'Significant remediation required', color: 'text-red-600' }
      ],
      businessImpact: [
        'Overall data reliability assessment',
        'Risk evaluation for data-driven decisions',
        'Prioritization of data improvement efforts',
        'Stakeholder confidence in data quality'
      ],
      weightDistribution: [
        { metric: 'Completeness', weight: '30%', reason: 'Critical for analysis' },
        { metric: 'Validity', weight: '30%', reason: 'Critical for processing' },
        { metric: 'Consistency', weight: '20%', reason: 'Important for standardization' },
        { metric: 'Accuracy', weight: '20%', reason: 'Important for reliability' }
      ]
    }
  ];

  const getIconColor = (color: string) => {
    const colors = {
      green: 'text-green-600',
      blue: 'text-blue-600',
      purple: 'text-purple-600',
      orange: 'text-orange-600',
      indigo: 'text-indigo-600'
    };
    return colors[color as keyof typeof colors] || 'text-gray-600';
  };

  const getBgColor = (color: string) => {
    const colors = {
      green: 'bg-green-50',
      blue: 'bg-blue-50',
      purple: 'bg-purple-50',
      orange: 'bg-orange-50',
      indigo: 'bg-indigo-50'
    };
    return colors[color as keyof typeof colors] || 'bg-gray-50';
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-6xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200 bg-blue-50">
          <div className="flex items-center">
            <BookOpen className="h-6 w-6 text-blue-600 mr-3" />
            <div>
              <h2 className="text-xl font-bold text-gray-900">Data Quality Metrics Guide</h2>
              <p className="text-sm text-gray-600 mt-1">Comprehensive formulas, calculations, and interpretations</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="h-6 w-6" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          <div className="space-y-4">
            {metricsData.map((metric) => {
              const Icon = metric.icon;
              const isExpanded = expandedSection === metric.id;
              
              return (
                <div key={metric.id} className="border border-gray-200 rounded-lg overflow-hidden">
                  {/* Metric Header */}
                  <button
                    onClick={() => toggleSection(metric.id)}
                    className={`w-full p-4 flex items-center justify-between ${getBgColor(metric.color)} hover:opacity-80 transition-opacity`}
                  >
                    <div className="flex items-center">
                      <Icon className={`h-5 w-5 mr-3 ${getIconColor(metric.color)}`} />
                      <h3 className="text-lg font-semibold text-gray-900">{metric.title}</h3>
                    </div>
                    {isExpanded ? (
                      <ChevronDown className="h-5 w-5 text-gray-500" />
                    ) : (
                      <ChevronRight className="h-5 w-5 text-gray-500" />
                    )}
                  </button>

                  {/* Expanded Content */}
                  {isExpanded && (
                    <div className="p-6 bg-white border-t border-gray-200">
                      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                        {/* Definition & Formula */}
                        <div className="space-y-4">
                          <div>
                            <h4 className="font-semibold text-gray-900 mb-2 flex items-center">
                              <Calculator className="h-4 w-4 mr-2" />
                              Definition & Formula
                            </h4>
                            <p className="text-sm text-gray-700 mb-3">{metric.definition}</p>
                            <div className="bg-gray-50 p-3 rounded-lg">
                              <code className="text-sm font-mono text-gray-800">{metric.formula}</code>
                            </div>
                          </div>

                          <div>
                            <h4 className="font-semibold text-gray-900 mb-2">Calculation Example</h4>
                            <div className="bg-gray-50 p-3 rounded-lg">
                              <pre className="text-xs text-gray-700 whitespace-pre-wrap">{metric.calculation}</pre>
                            </div>
                          </div>
                        </div>

                        {/* Interpretation & Business Impact */}
                        <div className="space-y-4">
                          <div>
                            <h4 className="font-semibold text-gray-900 mb-2">Score Interpretation</h4>
                            <div className="space-y-2">
                              {metric.interpretation.map((interp, index) => (
                                <div key={index} className="flex items-center justify-between text-sm">
                                  <span className={`font-medium ${interp.color}`}>{interp.range}</span>
                                  <span className="text-gray-600">{interp.level}</span>
                                  <span className="text-gray-500 text-xs">{interp.description}</span>
                                </div>
                              ))}
                            </div>
                          </div>

                          <div>
                            <h4 className="font-semibold text-gray-900 mb-2">Business Impact</h4>
                            <ul className="text-sm text-gray-700 space-y-1">
                              {metric.businessImpact.map((impact, index) => (
                                <li key={index} className="flex items-start">
                                  <span className="text-red-500 mr-2">•</span>
                                  {impact}
                                </li>
                              ))}
                            </ul>
                          </div>
                        </div>
                      </div>

                      {/* Additional Details */}
                      {metric.validationExamples && (
                        <div className="mt-6 pt-4 border-t border-gray-200">
                          <h4 className="font-semibold text-gray-900 mb-3">Validation Examples</h4>
                          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                            {metric.validationExamples.map((example, index) => (
                              <div key={index} className="bg-gray-50 p-3 rounded-lg">
                                <div className="font-medium text-sm text-gray-900 mb-2">{example.type}</div>
                                <div className="space-y-1 text-xs">
                                  <div className="text-green-600">✓ {example.valid}</div>
                                  <div className="text-red-600">✗ {example.invalid}</div>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {metric.consistencyChecks && (
                        <div className="mt-6 pt-4 border-t border-gray-200">
                          <h4 className="font-semibold text-gray-900 mb-3">Consistency Checks by Data Type</h4>
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {metric.consistencyChecks.map((check, index) => (
                              <div key={index} className="bg-purple-50 p-3 rounded-lg">
                                <div className="font-medium text-sm text-gray-900">{check.type}</div>
                                <div className="text-xs text-gray-600 mt-1">{check.check}</div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {metric.outlierDetection && (
                        <div className="mt-6 pt-4 border-t border-gray-200">
                          <h4 className="font-semibold text-gray-900 mb-3">Outlier Detection Method</h4>
                          <div className="bg-orange-50 p-4 rounded-lg">
                            <div className="font-medium text-sm text-gray-900 mb-2">{metric.outlierDetection.method}</div>
                            <ol className="text-sm text-gray-700 space-y-1">
                              {metric.outlierDetection.steps.map((step, index) => (
                                <li key={index} className="flex items-start">
                                  <span className="font-medium mr-2">{index + 1}.</span>
                                  {step}
                                </li>
                              ))}
                            </ol>
                          </div>
                        </div>
                      )}

                      {metric.weightDistribution && (
                        <div className="mt-6 pt-4 border-t border-gray-200">
                          <h4 className="font-semibold text-gray-900 mb-3">Weight Distribution Rationale</h4>
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {metric.weightDistribution.map((weight, index) => (
                              <div key={index} className="bg-indigo-50 p-3 rounded-lg">
                                <div className="flex justify-between items-center mb-1">
                                  <span className="font-medium text-sm text-gray-900">{weight.metric}</span>
                                  <span className="text-sm font-bold text-indigo-600">{weight.weight}</span>
                                </div>
                                <div className="text-xs text-gray-600">{weight.reason}</div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {/* Implementation Notes */}
          <div className="mt-8 bg-blue-50 rounded-lg p-6 border border-blue-200">
            <h3 className="font-semibold text-blue-900 mb-3 flex items-center">
              <HelpCircle className="h-5 w-5 mr-2" />
              Implementation Notes
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-blue-800">
              <div>
                <h4 className="font-medium mb-2">Performance Considerations</h4>
                <ul className="space-y-1 text-xs">
                  <li>• Calculations performed on data samples for large datasets (&gt;100k rows)</li>
                  <li>• Caching mechanisms for repeated quality assessments</li>
                  <li>• Parallel processing for multiple column analysis</li>
                </ul>
              </div>
              <div>
                <h4 className="font-medium mb-2">Customization Options</h4>
                <ul className="space-y-1 text-xs">
                  <li>• Adjustable outlier detection thresholds</li>
                  <li>• Custom validation patterns</li>
                  <li>• Configurable weight distributions</li>
                  <li>• Domain-specific quality rules</li>
                </ul>
              </div>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="border-t border-gray-200 px-6 py-4 bg-gray-50">
          <div className="flex justify-between items-center">
            <div className="text-sm text-gray-600">
              AI Data Platform - Quality Metrics v1.0
            </div>
            <button
              onClick={onClose}
              className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
            >
              Close Guide
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default QualityMetricsHelp;