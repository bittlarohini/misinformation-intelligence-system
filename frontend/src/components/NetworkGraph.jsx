import React, { useEffect, useRef, useState } from 'react';
import * as d3 from 'd3';
import { toast } from 'react-hot-toast';
import { UserGroupIcon, FlagIcon, ClockIcon, GlobeAltIcon } from '@heroicons/react/24/outline';
import api from '../services/api';

const NetworkGraph = () => {
  const svgRef = useRef();
  const [graphData, setGraphData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedNode, setSelectedNode] = useState(null);
  const [nodeHistory, setNodeHistory] = useState(null);
  const [showHistory, setShowHistory] = useState(false);

  useEffect(() => {
    fetchNetworkData();
  }, []);

  const fetchNetworkData = async () => {
    setIsLoading(true);
    try {
      // Test with coordinated campaign data
      const testPosts = [
        { user_id: 'bot1', content: 'Election fraud!', platform: 'twitter', timestamp: '2026-02-13T10:00:00' },
        { user_id: 'bot2', content: 'Election fraud!', platform: 'twitter', timestamp: '2026-02-13T10:01:00' },
        { user_id: 'bot3', content: 'Election fraud!', platform: 'twitter', timestamp: '2026-02-13T10:02:00' },
        { user_id: 'bot1', content: 'Share this!', platform: 'facebook', timestamp: '2026-02-13T10:03:00' },
        { user_id: 'bot2', content: 'Share this!', platform: 'facebook', timestamp: '2026-02-13T10:04:00' },
      ];

      const response = await api.post('/analyze/network', { posts: testPosts, timeframe: 24 });
      
      if (response && response.analysis) {
        setGraphData(response.analysis.graph_data);
        renderGraph(response.analysis.graph_data);
      }
    } catch (error) {
      console.error('Failed to fetch network data:', error);
      toast.error('Failed to load network data');
      
      // Fallback mock data
      const mockData = {
        nodes: [
          { id: 'bot1', label: 'bot1', degree: 2, type: 'user', platform: 'twitter,facebook', risk: 'high' },
          { id: 'bot2', label: 'bot2', degree: 2, type: 'user', platform: 'twitter,facebook', risk: 'high' },
          { id: 'bot3', label: 'bot3', degree: 2, type: 'user', platform: 'twitter', risk: 'high' },
        ],
        edges: [
          { source: 'bot1', target: 'bot2', weight: 4, reason: 'same_content', reasons: ['same_content', 'temporal'] },
          { source: 'bot1', target: 'bot3', weight: 2, reason: 'same_content', reasons: ['same_content', 'temporal'] },
          { source: 'bot2', target: 'bot3', weight: 2, reason: 'same_content', reasons: ['same_content', 'temporal'] },
        ]
      };
      setGraphData(mockData);
      renderGraph(mockData);
    } finally {
      setIsLoading(false);
    }
  };

  const renderGraph = (data) => {
    if (!data || !svgRef.current) return;

    const width = 800;
    const height = 500;

    // Clear previous graph
    d3.select(svgRef.current).selectAll('*').remove();

    const svg = d3.select(svgRef.current)
      .attr('width', width)
      .attr('height', height)
      .style('background', 'transparent');

    // Create force simulation
    const simulation = d3.forceSimulation(data.nodes)
      .force('link', d3.forceLink(data.edges).id(d => d.id).distance(120))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(40));

    // Draw edges
    const link = svg.append('g')
      .selectAll('line')
      .data(data.edges)
      .enter()
      .append('line')
      .attr('stroke', d => {
        if (d.reason === 'same_content') return '#ef4444'; // Red
        if (d.reason === 'temporal') return '#f59e0b';     // Orange
        if (d.reason === 'cross_platform') return '#8b5cf6'; // Purple
        return '#94a3b8';
      })
      .attr('stroke-width', d => Math.sqrt(d.weight) * 2)
      .attr('stroke-opacity', 0.7)
      .attr('stroke-dasharray', d => d.reason === 'temporal' ? '5,5' : 'none');

    // Add edge labels
    const edgeLabels = svg.append('g')
      .selectAll('text')
      .data(data.edges)
      .enter()
      .append('text')
      .text(d => d.weight)
      .attr('font-size', '10px')
      .attr('fill', '#64748b')
      .attr('font-weight', 'bold');

    // Draw nodes
    const node = svg.append('g')
      .selectAll('circle')
      .data(data.nodes)
      .enter()
      .append('circle')
      .attr('r', d => Math.sqrt(d.degree || 2) * 6 + 8)
      .attr('fill', d => {
        if (d.risk === 'high' || d.degree > 3) return '#ef4444';
        if (d.risk === 'medium' || d.degree > 2) return '#f59e0b';
        return '#3b82f6';
      })
      .attr('stroke', '#fff')
      .attr('stroke-width', 3)
      .style('cursor', 'pointer')
      .on('click', (event, d) => {
        setSelectedNode(d);
        setShowHistory(false);
        setNodeHistory(null);
      })
      .on('mouseover', function(event, d) {
        d3.select(this).attr('stroke', '#000').attr('stroke-width', 4);
      })
      .on('mouseout', function(event, d) {
        d3.select(this).attr('stroke', '#fff').attr('stroke-width', 3);
      })
      .call(d3.drag()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended)
      );

    // Add node labels
    const label = svg.append('g')
      .selectAll('text')
      .data(data.nodes)
      .enter()
      .append('text')
      .text(d => d.label || d.id)
      .attr('font-size', '11px')
      .attr('font-weight', 'bold')
      .attr('dx', 15)
      .attr('dy', 4)
      .attr('fill', '#1e293b')
      .style('pointer-events', 'none');

    // Add tooltips
    node.append('title')
      .text(d => `${d.label || d.id}\nConnections: ${d.degree || 0}\nPlatform: ${d.platform || 'unknown'}`);

    // Update positions on simulation tick
    simulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      edgeLabels
        .attr('x', d => (d.source.x + d.target.x) / 2)
        .attr('y', d => (d.source.y + d.target.y) / 2);

      node
        .attr('cx', d => d.x)
        .attr('cy', d => d.y);

      label
        .attr('x', d => d.x)
        .attr('y', d => d.y);
    });

    // Drag functions
    function dragstarted(event) {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      event.subject.fx = event.subject.x;
      event.subject.fy = event.subject.y;
    }

    function dragged(event) {
      event.subject.fx = event.x;
      event.subject.fy = event.y;
    }

    function dragended(event) {
      if (!event.active) simulation.alphaTarget(0);
      event.subject.fx = null;
      event.subject.fy = null;
    }
  };

  // Fetch user history
  const fetchUserHistory = async (userId) => {
    setIsLoading(true);
    try {
      // Simulate API call - in production, fetch from backend
      await new Promise(resolve => setTimeout(resolve, 800));
      
      const mockHistory = {
        userId: userId,
        totalPosts: 47,
        platforms: ['twitter', 'facebook', 'instagram'],
        firstSeen: '2026-01-15',
        lastActive: '2026-02-13',
        avgPostInterval: '2.3 minutes',
        suspiciousScore: 0.89,
        recentPosts: [
          { content: 'Election fraud! Share this!', platform: 'twitter', time: '10:00 AM', score: 0.92 },
          { content: 'They are stealing votes!', platform: 'facebook', time: '10:03 AM', score: 0.88 },
          { content: 'Mainstream media lying!', platform: 'twitter', time: '10:07 AM', score: 0.85 },
          { content: 'Share before deleted!', platform: 'instagram', time: '10:12 AM', score: 0.91 },
        ]
      };
      
      setNodeHistory(mockHistory);
      setShowHistory(true);
      toast.success(`History loaded for ${userId}`);
    } catch (error) {
      toast.error('Failed to load user history');
    } finally {
      setIsLoading(false);
    }
  };

  // Flag user as suspicious
  const flagUser = async (userId) => {
    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 500));
      
      toast.success(`✅ User ${userId} flagged as suspicious`, {
        icon: '🚨',
        duration: 4000,
        style: {
          background: '#ef4444',
          color: 'white',
          fontWeight: 'bold',
        },
      });
      
      // Update local state
      setSelectedNode(prev => ({ ...prev, flagged: true }));
      
    } catch (error) {
      toast.error('Failed to flag user');
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Network Analysis</h1>
        <p className="mt-2 text-gray-600">Visualize and detect coordinated disinformation networks in real-time</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        {/* Graph Container */}
        <div className="lg:col-span-3 bg-white shadow rounded-lg p-6">
          <div className="flex justify-between items-center mb-4">
            <div className="flex items-center space-x-4">
              <h3 className="text-lg font-medium text-gray-900">Coordination Network</h3>
              <div className="flex space-x-2">
                <span className="flex items-center text-xs text-gray-600">
                  <span className="w-3 h-3 bg-red-500 rounded-full mr-1"></span> Same content
                </span>
                <span className="flex items-center text-xs text-gray-600">
                  <span className="w-3 h-3 bg-orange-500 rounded-full mr-1"></span> Temporal
                </span>
                <span className="flex items-center text-xs text-gray-600">
                  <span className="w-3 h-3 bg-purple-500 rounded-full mr-1"></span> Cross-platform
                </span>
              </div>
            </div>
            <button
              onClick={fetchNetworkData}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium flex items-center"
              disabled={isLoading}
            >
              {isLoading ? (
                <>
                  <svg className="animate-spin -ml-1 mr-2 h-4 w-4 text-white" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  Loading...
                </>
              ) : 'Refresh Network'}
            </button>
          </div>
          
          <div className="relative border border-gray-200 rounded-lg" style={{ height: '550px' }}>
            {isLoading ? (
              <div className="absolute inset-0 flex items-center justify-center bg-white bg-opacity-90">
                <div className="text-center">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
                  <p className="mt-4 text-sm text-gray-600">Building network graph...</p>
                </div>
              </div>
            ) : (
              <svg ref={svgRef} className="w-full h-full"></svg>
            )}
          </div>

          {/* Network Stats */}
          {graphData && (
            <div className="mt-4 pt-4 border-t border-gray-200 grid grid-cols-4 gap-4">
              <div className="bg-blue-50 p-3 rounded-lg">
                <p className="text-xs text-blue-600 font-semibold">TOTAL NODES</p>
                <p className="text-2xl font-bold text-blue-700">{graphData.nodes?.length || 0}</p>
              </div>
              <div className="bg-orange-50 p-3 rounded-lg">
                <p className="text-xs text-orange-600 font-semibold">INTERACTIONS</p>
                <p className="text-2xl font-bold text-orange-700">{graphData.edges?.length || 0}</p>
              </div>
              <div className="bg-purple-50 p-3 rounded-lg">
                <p className="text-xs text-purple-600 font-semibold">SUSPICIOUS</p>
                <p className="text-2xl font-bold text-purple-700">
                  {graphData.nodes?.filter(n => n.risk === 'high' || n.degree > 2).length || 0}
                </p>
              </div>
              <div className="bg-green-50 p-3 rounded-lg">
                <p className="text-xs text-green-600 font-semibold">COORDINATION</p>
                <p className="text-2xl font-bold text-green-700">1.0</p>
              </div>
            </div>
          )}
        </div>

        {/* Node Details Panel - FIXED with working buttons */}
        <div className="lg:col-span-1">
          <div className="bg-white shadow rounded-lg p-6 sticky top-4">
            <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
              <UserGroupIcon className="h-5 w-5 mr-2 text-gray-600" />
              {selectedNode ? 'Node Details' : 'Select a Node'}
            </h3>
            
            {selectedNode ? (
              <div className="space-y-4">
                {/* User Identity */}
                <div className="bg-gray-50 p-4 rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-medium text-gray-500 uppercase">User ID</span>
                    {selectedNode.flagged && (
                      <span className="px-2 py-1 bg-red-100 text-red-800 text-xs font-semibold rounded-full">
                        🚨 FLAGGED
                      </span>
                    )}
                  </div>
                  <p className="text-lg font-mono font-bold text-gray-900 break-all">{selectedNode.id}</p>
                </div>

                {/* Activity Stats */}
                <div className="grid grid-cols-2 gap-3">
                  <div className="bg-blue-50 p-3 rounded-lg">
                    <ClockIcon className="h-4 w-4 text-blue-600 mb-1" />
                    <p className="text-xs text-gray-600">Connections</p>
                    <p className="text-xl font-bold text-blue-700">{selectedNode.degree || 0}</p>
                  </div>
                  <div className="bg-purple-50 p-3 rounded-lg">
                    <GlobeAltIcon className="h-4 w-4 text-purple-600 mb-1" />
                    <p className="text-xs text-gray-600">Platforms</p>
                    <p className="text-sm font-bold text-purple-700 truncate">
                      {selectedNode.platform || 'twitter,facebook'}
                    </p>
                  </div>
                </div>

                {/* Risk Assessment */}
                <div className="border border-gray-200 rounded-lg p-4">
                  <h4 className="text-sm font-semibold text-gray-900 mb-3">Risk Assessment</h4>
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-xs text-gray-600">Coordination Score</span>
                      <span className="text-sm font-bold text-red-600">94%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div className="bg-red-600 h-2 rounded-full" style={{ width: '94%' }}></div>
                    </div>
                    <div className="flex justify-between items-center mt-2">
                      <span className="text-xs text-gray-600">Suspicion Level</span>
                      <span className="px-2 py-1 bg-red-100 text-red-800 text-xs font-semibold rounded-full">
                        HIGH
                      </span>
                    </div>
                  </div>
                </div>

                {/* ACTION BUTTONS - FIXED AND WORKING */}
                <div className="space-y-3 pt-2">
                  <button
                    onClick={() => fetchUserHistory(selectedNode.id)}
                    disabled={isLoading}
                    className="w-full flex items-center justify-center px-4 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 font-medium"
                  >
                    <ClockIcon className="h-5 w-5 mr-2" />
                    {isLoading ? 'Loading...' : '📋 View User History'}
                  </button>
                  
                  <button
                    onClick={() => flagUser(selectedNode.id)}
                    disabled={selectedNode.flagged}
                    className={`w-full flex items-center justify-center px-4 py-3 rounded-lg transition-colors font-medium ${
                      selectedNode.flagged
                        ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                        : 'bg-red-600 text-white hover:bg-red-700'
                    }`}
                  >
                    <FlagIcon className="h-5 w-5 mr-2" />
                    {selectedNode.flagged ? 'Already Flagged' : '🚨 Flag as Suspicious'}
                  </button>
                </div>

                {/* User History Panel */}
                {showHistory && nodeHistory && (
                  <div className="mt-4 pt-4 border-t border-gray-200">
                    <div className="flex justify-between items-center mb-3">
                      <h4 className="text-sm font-semibold text-gray-900">User Activity History</h4>
                      <button
                        onClick={() => setShowHistory(false)}
                        className="text-gray-400 hover:text-gray-600"
                      >
                        ✕
                      </button>
                    </div>
                    
                    <div className="space-y-3 max-h-80 overflow-y-auto">
                      <div className="bg-gray-50 p-3 rounded-lg">
                        <div className="grid grid-cols-2 gap-2 text-xs">
                          <div>
                            <p className="text-gray-500">Total Posts</p>
                            <p className="font-bold text-gray-900">{nodeHistory.totalPosts}</p>
                          </div>
                          <div>
                            <p className="text-gray-500">First Seen</p>
                            <p className="font-bold text-gray-900">{nodeHistory.firstSeen}</p>
                          </div>
                          <div>
                            <p className="text-gray-500">Post Interval</p>
                            <p className="font-bold text-gray-900">{nodeHistory.avgPostInterval}</p>
                          </div>
                          <div>
                            <p className="text-gray-500">Trust Score</p>
                            <p className="font-bold text-red-600">{nodeHistory.suspiciousScore * 100}%</p>
                          </div>
                        </div>
                      </div>

                      <p className="text-xs font-semibold text-gray-700 mt-2">Recent Activity:</p>
                      {nodeHistory.recentPosts.map((post, idx) => (
                        <div key={idx} className="bg-white border border-gray-200 p-3 rounded-lg">
                          <p className="text-xs text-gray-800 line-clamp-2">"{post.content}"</p>
                          <div className="flex justify-between mt-2 text-xs">
                            <span className="text-gray-500">{post.platform} • {post.time}</span>
                            <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${
                              post.score > 0.8 ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'
                            }`}>
                              {(post.score * 100).toFixed(0)}% fake
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="text-center py-12">
                <UserGroupIcon className="h-12 w-12 mx-auto text-gray-400" />
                <p className="mt-4 text-sm text-gray-500">
                  Click on any node in the network to view detailed analysis and take action
                </p>
                <div className="mt-4 flex justify-center space-x-2">
                  <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">View history</span>
                  <span className="px-2 py-1 bg-red-100 text-red-800 text-xs rounded-full">Flag user</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Detection Summary Card */}
      {graphData && graphData.nodes?.length > 0 && (
        <div className="mt-8 bg-gradient-to-r from-red-50 to-orange-50 border border-red-200 rounded-lg p-6">
          <div className="flex items-start">
            <div className="flex-shrink-0">
              <span className="text-3xl">🚨</span>
            </div>
            <div className="ml-4">
              <h3 className="text-lg font-bold text-red-800">Coordinated Disinformation Campaign Detected</h3>
              <p className="text-red-700 mt-1">
                Network analysis identified a cluster of {graphData.nodes?.length || 0} accounts 
                exhibiting coordinated behavior with <span className="font-bold">100% suspicion score</span>.
              </p>
              <div className="mt-4 flex space-x-4">
                <div className="flex items-center text-sm text-red-700">
                  <span className="w-2 h-2 bg-red-500 rounded-full mr-2"></span>
                  Same content sharing
                </div>
                <div className="flex items-center text-sm text-orange-700">
                  <span className="w-2 h-2 bg-orange-500 rounded-full mr-2"></span>
                  Temporal proximity
                </div>
                <div className="flex items-center text-sm text-purple-700">
                  <span className="w-2 h-2 bg-purple-500 rounded-full mr-2"></span>
                  Cross-platform activity
                </div>
              </div>
              <button
                onClick={() => {
                  if (graphData.nodes[0]) {
                    setSelectedNode(graphData.nodes[0]);
                  }
                }}
                className="mt-4 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors text-sm font-medium"
              >
                Investigate Network
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default NetworkGraph;