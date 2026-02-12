import React from 'react';
import { motion } from 'framer-motion';
import {
  CheckCircleIcon,
  XCircleIcon,
  ExclamationTriangleIcon,
  InformationCircleIcon,
  ShieldExclamationIcon,
  DocumentTextIcon,
  PhotoIcon,
  UserGroupIcon
} from '@heroicons/react/24/outline';

const ExplainabilityCard = ({ detection, explanation, contentType }) => {
  const getTypeIcon = () => {
    switch(contentType) {
      case 'fake_news': return <DocumentTextIcon className="h-6 w-6" />;
      case 'deepfake': return <PhotoIcon className="h-6 w-6" />;
      case 'coordinated': return <UserGroupIcon className="h-6 w-6" />;
      default: return <ShieldExclamationIcon className="h-6 w-6" />;
    }
  };

  const getConfidenceColor = (score) => {
    if (score > 0.8) return 'text-red-600 bg-red-100';
    if (score > 0.6) return 'text-yellow-600 bg-yellow-100';
    return 'text-blue-600 bg-blue-100';
  };

  const getSeverityColor = (severity) => {
    switch(severity) {
      case 'high': return 'bg-red-100 text-red-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'low': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white shadow rounded-lg overflow-hidden"
    >
      {/* Header */}
      <div className="px-6 py-4 bg-gray-50 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className={`p-2 rounded-lg ${
              detection?.is_fake || detection?.is_deepfake
                ? 'bg-red-100 text-red-600'
                : 'bg-green-100 text-green-600'
            }`}>
              {detection?.is_fake || detection?.is_deepfake
                ? <XCircleIcon className="h-6 w-6" />
                : <CheckCircleIcon className="h-6 w-6" />
              }
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900">
                {detection?.is_fake || detection?.is_deepfake
                  ? 'Misinformation Detected'
                  : 'Content Appears Authentic'
                }
              </h3>
              <p className="text-sm text-gray-500">
                {explanation?.summary || 'Analysis complete'}
              </p>
            </div>
          </div>
          
          <div className={`px-3 py-1 rounded-full text-sm font-semibold ${getConfidenceColor(explanation?.confidence_score || detection?.confidence)}`}>
            {(explanation?.confidence_score * 100 || detection?.confidence * 100 || 0).toFixed(0)}% Confidence
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="px-6 py-4">
        {/* Key Evidence */}
        {explanation?.key_evidence && explanation.key_evidence.length > 0 && (
          <div className="mb-6">
            <h4 className="text-sm font-semibold text-gray-900 mb-3 flex items-center">
              <ExclamationTriangleIcon className="h-4 w-4 mr-2 text-yellow-500" />
              Key Evidence
            </h4>
            <div className="space-y-2">
              {explanation.key_evidence.map((evidence, idx) => (
                <div key={idx} className="flex items-start space-x-2">
                  <span className={`mt-0.5 px-2 py-0.5 text-xs font-semibold rounded ${getSeverityColor(evidence.severity)}`}>
                    {evidence.severity}
                  </span>
                  <div>
                    <p className="text-sm text-gray-700">{evidence.content}</p>
                    {evidence.reason && (
                      <p className="text-xs text-gray-500 mt-0.5">{evidence.reason}</p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Detailed Explanation */}
        {explanation?.detailed_explanation && (
          <div className="mb-6">
            <h4 className="text-sm font-semibold text-gray-900 mb-2">
              Detailed Analysis
            </h4>
            <div className="bg-gray-50 rounded-lg p-4">
              <div className="prose prose-sm max-w-none text-gray-700">
                {explanation.detailed_explanation.split('\n').map((line, i) => {
                  if (line.startsWith('##')) {
                    return <h5 key={i} className="text-sm font-semibold mt-2 first:mt-0">{line.replace('##', '').trim()}</h5>;
                  }
                  if (line.startsWith('-')) {
                    return <li key={i} className="text-sm ml-4">{line.replace('-', '').trim()}</li>;
                  }
                  if (line.startsWith('**') && line.endsWith('**')) {
                    return <p key={i} className="text-sm font-semibold">{line.replace(/\*\*/g, '')}</p>;
                  }
                  return line.trim() ? <p key={i} className="text-sm">{line}</p> : <br key={i} />;
                })}
              </div>
            </div>
          </div>
        )}

        {/* Suspicious Segments */}
        {detection?.suspicious_segments && detection.suspicious_segments.length > 0 && (
          <div className="mb-6">
            <h4 className="text-sm font-semibold text-gray-900 mb-3">
              Suspicious Text Segments
            </h4>
            <div className="space-y-2">
              {detection.suspicious_segments.map((segment, idx) => (
                <div key={idx} className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
                  <p className="text-sm text-gray-900 font-mono">"{segment.text}"</p>
                  <p className="text-xs text-gray-600 mt-1">{segment.reason}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Artifacts */}
        {detection?.artifacts && detection.artifacts.length > 0 && (
          <div className="mb-6">
            <h4 className="text-sm font-semibold text-gray-900 mb-3">
              Detected Artifacts
            </h4>
            <div className="space-y-2">
              {detection.artifacts.map((artifact, idx) => (
                <div key={idx} className="flex items-center justify-between bg-gray-50 rounded-lg p-3">
                  <div>
                    <p className="text-sm text-gray-900">{artifact.description}</p>
                    <p className="text-xs text-gray-500">Type: {artifact.type}</p>
                  </div>
                  <span className={`px-2 py-1 text-xs font-semibold rounded ${getSeverityColor(artifact.severity)}`}>
                    {artifact.severity}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Recommendations */}
        {explanation?.recommendations && explanation.recommendations.length > 0 && (
          <div>
            <h4 className="text-sm font-semibold text-gray-900 mb-3 flex items-center">
              <InformationCircleIcon className="h-4 w-4 mr-2 text-blue-500" />
              Recommendations
            </h4>
            <div className="bg-blue-50 rounded-lg p-4">
              <ul className="space-y-2">
                {explanation.recommendations.map((rec, idx) => (
                  <li key={idx} className="text-sm text-gray-700 flex items-start">
                    <span className="mr-2">•</span>
                    {rec}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="px-6 py-3 bg-gray-50 border-t border-gray-200">
        <div className="flex items-center justify-between text-xs text-gray-500">
          <span>Analysis ID: {Math.random().toString(36).substr(2, 9)}</span>
          <span>{explanation?.timestamp ? new Date(explanation.timestamp).toLocaleString() : new Date().toLocaleString()}</span>
        </div>
      </div>
    </motion.div>
  );
};

export default ExplainabilityCard;