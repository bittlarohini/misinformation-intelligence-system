import React, { useState } from 'react';
import { motion } from 'framer-motion';

const PlatformSelector = ({ onPlatformChange }) => {
  const [selectedPlatforms, setSelectedPlatforms] = useState([
    'twitter', 'facebook', 'instagram'
  ]);

  const platforms = [
    { id: 'twitter', name: 'Twitter', icon: '🐦', color: 'bg-blue-400' },
    { id: 'facebook', name: 'Facebook', icon: '📘', color: 'bg-blue-600' },
    { id: 'instagram', name: 'Instagram', icon: '📷', color: 'bg-pink-500' },
    { id: 'tiktok', name: 'TikTok', icon: '🎵', color: 'bg-black' },
    { id: 'youtube', name: 'YouTube', icon: '▶️', color: 'bg-red-600' },
    { id: 'telegram', name: 'Telegram', icon: '✈️', color: 'bg-blue-500' },
  ];

  const togglePlatform = (platformId) => {
    setSelectedPlatforms(prev => {
      if (prev.includes(platformId)) {
        return prev.filter(p => p !== platformId);
      } else {
        return [...prev, platformId];
      }
    });
  };

  return (
    <div className="bg-white shadow rounded-lg p-6">
      <h3 className="text-lg font-medium text-gray-900 mb-4">Platform Monitoring</h3>
      <div className="space-y-3">
        {platforms.map((platform) => (
          <motion.div
            key={platform.id}
            whileHover={{ scale: 1.02 }}
            className="flex items-center justify-between"
          >
            <label className="flex items-center space-x-3 cursor-pointer">
              <input
                type="checkbox"
                checked={selectedPlatforms.includes(platform.id)}
                onChange={() => togglePlatform(platform.id)}
                className="h-4 w-4 text-blue-600 rounded border-gray-300 focus:ring-blue-500"
              />
              <span className="text-2xl">{platform.icon}</span>
              <span className="text-sm font-medium text-gray-700">{platform.name}</span>
            </label>
            
            {selectedPlatforms.includes(platform.id) && (
              <span className={`px-2 py-1 text-xs text-white rounded ${platform.color}`}>
                Active
              </span>
            )}
          </motion.div>
        ))}
      </div>

      <div className="mt-6 pt-6 border-t border-gray-200">
        <button 
          onClick={() => onPlatformChange?.(selectedPlatforms)}
          className="w-full btn-primary"
        >
          Apply Platform Filters
        </button>
      </div>
    </div>
  );
};

export default PlatformSelector;