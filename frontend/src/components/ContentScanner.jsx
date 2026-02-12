import React, { useState } from 'react';
import { toast } from 'react-hot-toast';
import api from '../services/api';

const ContentScanner = () => {
  const [text, setText] = useState('');
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('text'); // 'text' or 'image'

  // ============================================
  // TEXT ANALYSIS
  // ============================================
  const analyzeText = async () => {
    if (!text.trim()) {
      toast.error('Please enter text to analyze');
      return;
    }
    
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('text', text);
      formData.append('language', 
        /[\u0900-\u097F]/.test(text) ? 'hi' : 'en'
      );
      
      const response = await api.post('/detect/fake-news', formData);
      
      if (response && response.detection) {
        setResult(response.detection);
        toast.success('Text analysis complete!');
      }
    } catch (error) {
      console.error('Analysis error:', error);
      toast.error(error.response?.data?.detail || 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  // ============================================
  // IMAGE ANALYSIS - FIXED AND WORKING!
  // ============================================
  const analyzeImage = async () => {
    if (!file) {
      toast.error('Please select an image to analyze');
      return;
    }
    
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('media_type', 'image');
      
      const response = await api.post('/detect/deepfake', formData);
      
      if (response && response.detection) {
        setResult(response.detection);
        toast.success('Image analysis complete!');
      }
    } catch (error) {
      console.error('Image analysis error:', error);
      toast.error(error.response?.data?.detail || 'Image analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files[0]) {
      const selectedFile = e.target.files[0];
      // Check if it's an image
      if (!selectedFile.type.startsWith('image/')) {
        toast.error('Please select an image file');
        return;
      }
      // Check file size (max 10MB)
      if (selectedFile.size > 10 * 1024 * 1024) {
        toast.error('File size too large. Max 10MB');
        return;
      }
      setFile(selectedFile);
      setResult(null); // Clear previous results
    }
  };

  const clearFile = () => {
    setFile(null);
    setResult(null);
  };

  // ============================================
  // UI HELPER FUNCTIONS
  // ============================================
  const getRiskColor = (riskLevel) => {
    if (!riskLevel) return 'bg-gray-100 text-gray-800';
    if (riskLevel.includes('HIGH') || riskLevel.includes('AI')) return 'bg-red-100 border-red-300 text-red-800';
    if (riskLevel.includes('MEDIUM')) return 'bg-orange-100 border-orange-300 text-orange-800';
    if (riskLevel.includes('LOW')) return 'bg-yellow-100 border-yellow-300 text-yellow-800';
    return 'bg-green-100 border-green-300 text-green-800';
  };

  const getScoreColor = (score) => {
    if (score > 0.7) return 'text-red-600';
    if (score > 0.4) return 'text-orange-600';
    if (score > 0.2) return 'text-yellow-600';
    return 'text-green-600';
  };

  // ============================================
  // RENDER UI
  // ============================================
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Content Scanner</h1>
        <p className="mt-2 text-gray-600">
          Analyze text and images for misinformation, deepfakes, and manipulation
        </p>
      </div>
      
      {/* ======================================== */}
      {/* TAB NAVIGATION - TEXT / IMAGE */}
      {/* ======================================== */}
      <div className="border-b border-gray-200 mb-8">
        <nav className="-mb-px flex space-x-8">
          <button
            onClick={() => {
              setActiveTab('text');
              setResult(null);
              setText('');
            }}
            className={`py-4 px-1 border-b-2 font-medium text-sm flex items-center ${
              activeTab === 'text'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <span className="mr-2">📝</span>
            Text Analysis
          </button>
          <button
            onClick={() => {
              setActiveTab('image');
              setResult(null);
              setFile(null);
            }}
            className={`py-4 px-1 border-b-2 font-medium text-sm flex items-center ${
              activeTab === 'image'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <span className="mr-2">🖼️</span>
            Image Analysis
          </button>
        </nav>
      </div>
      
      {/* ======================================== */}
      {/* MAIN CONTENT GRID */}
      {/* ======================================== */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* ======================================== */}
        {/* LEFT COLUMN - INPUT SECTION */}
        {/* ======================================== */}
        <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-100">
          <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
            {activeTab === 'text' ? (
              <>
                <span className="text-2xl mr-2">📄</span>
                Enter Text to Analyze
              </>
            ) : (
              <>
                <span className="text-2xl mr-2">🖼️</span>
                Upload Image to Analyze
              </>
            )}
          </h2>
          
          {/* TEXT INPUT TAB */}
          {activeTab === 'text' && (
            <div>
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                rows={8}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
                placeholder="Paste article text, social media post, or any content..."
              />
              <div className="mt-2 flex justify-between items-center">
                <span className="text-xs text-gray-500">
                  {text.length} characters
                </span>
                {/[\u0900-\u097F]/.test(text) && (
                  <span className="px-2 py-1 bg-orange-100 text-orange-800 text-xs rounded-full">
                    🔤 Hindi detected
                  </span>
                )}
              </div>
              <button
                onClick={analyzeText}
                disabled={loading || !text.trim()}
                className="mt-4 w-full bg-gradient-to-r from-blue-600 to-blue-700 text-white px-6 py-3 rounded-lg hover:from-blue-700 hover:to-blue-800 transition-all disabled:opacity-50 disabled:cursor-not-allowed font-medium flex items-center justify-center"
              >
                {loading ? (
                  <>
                    <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Analyzing Text...
                  </>
                ) : (
                  <>
                    <span className="mr-2">🔍</span>
                    Analyze Text
                  </>
                )}
              </button>
            </div>
          )}
          
          {/* IMAGE UPLOAD TAB - FIXED AND WORKING! */}
          {activeTab === 'image' && (
            <div>
              {!file ? (
                <div className="mt-2 flex justify-center px-6 pt-5 pb-6 border-3 border-dashed border-gray-300 rounded-xl hover:border-blue-400 transition-colors bg-gray-50">
                  <div className="space-y-3 text-center">
                    <div className="text-6xl mb-2">🖼️</div>
                    <div className="flex text-sm text-gray-600">
                      <label
                        htmlFor="file-upload"
                        className="relative cursor-pointer bg-white rounded-md font-medium text-blue-600 hover:text-blue-500 focus-within:outline-none focus-within:ring-2 focus-within:ring-offset-2 focus-within:ring-blue-500 px-4 py-2 border border-blue-200 hover:border-blue-300 transition-colors"
                      >
                        <span>📤 Upload an image</span>
                        <input
                          id="file-upload"
                          name="file-upload"
                          type="file"
                          className="sr-only"
                          accept="image/*"
                          onChange={handleFileChange}
                        />
                      </label>
                      <p className="pl-3 self-center">or drag and drop</p>
                    </div>
                    <p className="text-xs text-gray-500">
                      PNG, JPG, JPEG, GIF up to 10MB
                    </p>
                    <p className="text-xs text-gray-400">
                      Supports: Photos, Screenshots, AI-generated images
                    </p>
                  </div>
                </div>
              ) : (
                <div className="border border-gray-200 rounded-xl p-5 bg-gray-50">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-4">
                      <div className="p-3 bg-blue-100 rounded-xl">
                        <span className="text-2xl">🖼️</span>
                      </div>
                      <div>
                        <p className="text-sm font-semibold text-gray-900 break-all">
                          {file.name}
                        </p>
                        <p className="text-xs text-gray-500 mt-1">
                          {(file.size / 1024).toFixed(2)} KB • {file.type}
                        </p>
                      </div>
                    </div>
                    <button
                      onClick={clearFile}
                      className="text-gray-400 hover:text-gray-600 p-2 hover:bg-gray-200 rounded-full transition-colors"
                      title="Remove file"
                    >
                      <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </button>
                  </div>
                  
                  {/* Image Preview */}
                  <div className="mt-3 mb-4 rounded-lg overflow-hidden border border-gray-200 bg-white p-2">
                    <img
                      src={URL.createObjectURL(file)}
                      alt="Preview"
                      className="max-h-48 mx-auto object-contain"
                      onLoad={() => URL.revokeObjectURL(file)}
                    />
                  </div>
                  
                  <button
                    onClick={analyzeImage}
                    disabled={loading}
                    className="w-full bg-gradient-to-r from-blue-600 to-blue-700 text-white px-6 py-3 rounded-lg hover:from-blue-700 hover:to-blue-800 transition-all disabled:opacity-50 font-medium flex items-center justify-center"
                  >
                    {loading ? (
                      <>
                        <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                        Analyzing Image...
                      </>
                    ) : (
                      <>
                        <span className="mr-2">🔍</span>
                        Analyze Image
                      </>
                    )}
                  </button>
                </div>
              )}
            </div>
          )}
        </div>

        {/* ======================================== */}
        {/* RIGHT COLUMN - RESULTS SECTION */}
        {/* ======================================== */}
        <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-100">
          <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
            <span className="text-2xl mr-2">📊</span>
            Analysis Results
          </h2>
          
          {result ? (
            <div className="space-y-6">
              {/* Risk Level Banner */}
              <div className={`p-5 rounded-xl border-2 ${getRiskColor(result.risk_level)}`}>
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4">
                    <span className="text-4xl">
                      {result.verdict?.includes('❌') ? '❌' : 
                       result.verdict?.includes('⚠️') ? '⚠️' : '✅'}
                    </span>
                    <div>
                      <p className="font-bold text-lg">{result.risk_level || 'Analysis Complete'}</p>
                      <p className="text-sm font-medium mt-1">{result.verdict || 'Result'}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-sm opacity-75">Confidence</p>
                    <p className={`text-3xl font-bold ${getScoreColor(result.fake_score || result.confidence)}`}>
                      {((result.fake_score || result.confidence || 0) * 100).toFixed(0)}%
                    </p>
                  </div>
                </div>
              </div>

              {/* Misinformation Score Bar */}
              <div className="bg-gray-50 p-5 rounded-xl">
                <p className="text-sm font-semibold text-gray-700 mb-3">
                  {activeTab === 'text' ? '📝 Misinformation Score' : '🖼️ Deepfake Score'}
                </p>
                <div className="flex items-center">
                  <div className="flex-1 h-4 bg-gray-200 rounded-full overflow-hidden">
                    <div 
                      className={`h-full ${
                        (result.fake_score || result.confidence || 0) > 0.7 ? 'bg-red-500' : 
                        (result.fake_score || result.confidence || 0) > 0.4 ? 'bg-orange-500' : 
                        (result.fake_score || result.confidence || 0) > 0.2 ? 'bg-yellow-500' : 'bg-green-500'
                      }`}
                      style={{ width: `${((result.fake_score || result.confidence || 0) * 100)}%` }}
                    ></div>
                  </div>
                  <span className="ml-4 font-bold text-lg">
                    {((result.fake_score || result.confidence || 0) * 100).toFixed(0)}%
                  </span>
                </div>
              </div>

              {/* Detection Reasons */}
              {result.reasons && result.reasons.length > 0 && (
                <div>
                  <p className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
                    <span className="text-lg mr-2">🔍</span>
                    Detection Analysis:
                  </p>
                  <ul className="space-y-2">
                    {result.reasons.map((reason, i) => (
                      <li key={i} className="text-sm p-3 bg-gray-50 rounded-lg flex items-start border-l-4 border-blue-500">
                        <span className="mr-3 text-lg">
                          {reason.includes('🤖') ? '🤖' : 
                           reason.includes('🎭') ? '🎭' : 
                           reason.includes('📱') ? '📱' : 
                           reason.includes('✂️') ? '✂️' : 
                           reason.includes('⚠️') ? '⚠️' : 
                           reason.includes('✅') ? '✅' : '•'}
                        </span>
                        <span className="flex-1">{reason.replace(/[🤖🎭📱✂️⚠️✅❌🎨📸🔄📷🎞️🔍💡]/g, '').trim()}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Detailed Scores Grid */}
              {result.scores && (
                <div className="border-t pt-4">
                  <p className="text-sm font-semibold text-gray-700 mb-3">📊 Detailed Indicators:</p>
                  <div className="grid grid-cols-2 gap-3">
                    {Object.entries(result.scores).map(([key, value]) => (
                      <div key={key} className="flex justify-between items-center bg-gray-50 p-3 rounded-lg">
                        <span className="text-xs text-gray-600 capitalize">
                          {key.replace(/_/g, ' ')}:
                        </span>
                        <span className={`text-sm font-bold ${getScoreColor(value)}`}>
                          {(value * 100).toFixed(0)}%
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Image Info */}
              {result.image_info && (
                <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
                  <p className="text-xs font-semibold text-blue-800 mb-2">🖼️ Image Information</p>
                  <div className="grid grid-cols-2 gap-2 text-xs text-blue-700">
                    <div>📏 Dimensions: {result.image_info.width}x{result.image_info.height}</div>
                    <div>📁 Format: {result.image_info.format}</div>
                    <div>💾 Size: {result.image_info.size_kb}KB</div>
                    <div>🎨 Mode: {result.image_info.mode}</div>
                  </div>
                </div>
              )}

              {/* Timestamp */}
              <div className="text-xs text-gray-400 pt-2 border-t flex justify-between items-center">
                <span>🕒 {result.timestamp ? new Date(result.timestamp).toLocaleString() : new Date().toLocaleString()}</span>
                <span className="px-2 py-1 bg-gray-100 rounded-full">
                  {result.explanation?.method || 'rule_based'}
                </span>
              </div>
            </div>
          ) : (
            <div className="text-center py-16 px-4">
              <div className="text-7xl mb-6">
                {activeTab === 'text' ? '📝' : '🖼️'}
              </div>
              <p className="text-gray-500 text-lg font-medium">No analysis yet</p>
              <p className="text-sm text-gray-400 mt-3 max-w-xs mx-auto">
                {activeTab === 'text' 
                  ? 'Enter text above and click "Analyze Text" to detect misinformation'
                  : 'Upload an image above and click "Analyze Image" to detect deepfakes'
                }
              </p>
              <div className="mt-6 flex justify-center space-x-2">
                {activeTab === 'text' ? (
                  <>
                    <span className="px-3 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">Fake News</span>
                    <span className="px-3 py-1 bg-orange-100 text-orange-800 text-xs rounded-full">Clickbait</span>
                    <span className="px-3 py-1 bg-purple-100 text-purple-800 text-xs rounded-full">Conspiracy</span>
                  </>
                ) : (
                  <>
                    <span className="px-3 py-1 bg-red-100 text-red-800 text-xs rounded-full">Deepfake</span>
                    <span className="px-3 py-1 bg-orange-100 text-orange-800 text-xs rounded-full">Manipulated</span>
                    <span className="px-3 py-1 bg-green-100 text-green-800 text-xs rounded-full">Authentic</span>
                  </>
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Info Cards */}
      <div className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-5 border border-blue-200">
          <div className="flex items-center space-x-3">
            <span className="text-3xl">📝</span>
            <div>
              <h3 className="font-semibold text-blue-900">Text Analysis</h3>
              <p className="text-xs text-blue-700 mt-1">Detects fake news, clickbait, conspiracy theories, and multilingual misinformation</p>
            </div>
          </div>
        </div>
        <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-xl p-5 border border-purple-200">
          <div className="flex items-center space-x-3">
            <span className="text-3xl">🖼️</span>
            <div>
              <h3 className="font-semibold text-purple-900">Image Analysis</h3>
              <p className="text-xs text-purple-700 mt-1">Detects AI-generated deepfakes, Photoshop edits, FaceApp filters, and screenshots</p>
            </div>
          </div>
        </div>
        <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-xl p-5 border border-green-200">
          <div className="flex items-center space-x-3">
            <span className="text-3xl">✅</span>
            <div>
              <h3 className="font-semibold text-green-900">Explainable AI</h3>
              <p className="text-xs text-green-700 mt-1">Every detection includes specific reasons, confidence scores, and risk levels</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ContentScanner;