import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { Toaster, toast } from 'react-hot-toast';
import Dashboard from './components/Dashboard';
import ContentScanner from './components/ContentScanner';
import NetworkGraph from './components/NetworkGraph';
import ExplainabilityCard from './components/ExplainabilityCard';
import api from './services/api';

function App() {
  const [systemStatus, setSystemStatus] = useState('checking');
  const [capabilities, setCapabilities] = useState({});

  useEffect(() => {
    checkSystemHealth();
    fetchCapabilities();
  }, []);

  const checkSystemHealth = async () => {
    try {
      const response = await api.get('/health');
      setSystemStatus(response.status);
      toast.success('Connected to backend!');
    } catch (error) {
      console.error('Health check failed:', error);
      setSystemStatus('unavailable');
    }
  };

  const fetchCapabilities = async () => {
    try {
      const response = await api.get('/capabilities');
      console.log('Capabilities:', response);
      setCapabilities(response);
    } catch (error) {
      console.error('Failed to fetch capabilities:', error);
      setCapabilities({
        detectors: ['fake_news', 'deepfake'],
        analyzers: ['network', 'provenance'],
        explainability: true,
        multilingual: true,
        platforms: ['twitter', 'facebook', 'instagram']
      });
    }
  };

  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Toaster position="top-right" />
        
        {/* Navigation */}
        <nav className="bg-white shadow-lg">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between h-16">
              <div className="flex items-center space-x-8">
                <Link to="/" className="flex items-center">
                  <span className="text-xl font-bold text-blue-600">
                    🛡️ MisinfoIntel
                  </span>
                </Link>
                
                <div className="hidden sm:flex sm:space-x-8">
                  <Link
                    to="/"
                    className="text-gray-700 hover:text-blue-600 px-3 py-2 text-sm font-medium"
                  >
                    Dashboard
                  </Link>
                  <Link
                    to="/scan"
                    className="text-gray-700 hover:text-blue-600 px-3 py-2 text-sm font-medium"
                  >
                    Scan Content
                  </Link>
                  <Link
                    to="/network"
                    className="text-gray-700 hover:text-blue-600 px-3 py-2 text-sm font-medium"
                  >
                    Network Analysis
                  </Link>
                  {/* REPORT LINK ADDED HERE */}
                  <a
                    href="/reports/explainability_report.html"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-indigo-600 hover:text-indigo-800 px-3 py-2 text-sm font-medium flex items-center"
                  >
                    <span className="mr-1">📊</span>
                    Report
                  </a>
                </div>
              </div>
              
              {/* System Status */}
              <div className="flex items-center">
                <div className={`h-2 w-2 rounded-full mr-2 ${
                  systemStatus === 'healthy' || systemStatus === 'ok' ? 'bg-green-500 animate-pulse' : 'bg-red-500'
                }`} />
                <span className="text-sm text-gray-600">
                  {systemStatus === 'healthy' || systemStatus === 'ok' ? 'Backend Online' : 'Backend Offline'}
                </span>
              </div>
            </div>
          </div>
        </nav>

        {/* Main Content */}
        <main className="py-10">
          <Routes>
            <Route path="/" element={<Dashboard capabilities={capabilities} />} />
            <Route path="/scan" element={<ContentScanner />} />
            <Route path="/network" element={<NetworkGraph />} />
            <Route path="/explain/:id" element={<ExplainabilityCard />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;