import axios from 'axios';
import toast from 'react-hot-toast';

// IMPORTANT: Use the EXACT base URL that matches your backend
// Your backend routes are at http://localhost:8000/detect/fake-news etc.
// NOT at http://localhost:8000/api/v1/...
const api = axios.create({
  baseURL: 'http://localhost:8000',  // NO /api/v1 prefix!
  timeout: 30000,
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log(`🚀 API Request: ${config.method.toUpperCase()} ${config.baseURL}${config.url}`);
    
    // Don't set Content-Type for FormData - browser will set it with boundary
    if (config.data instanceof FormData) {
      delete config.headers['Content-Type'];
    }
    return config;
  },
  (error) => {
    console.error('Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    console.log('✅ API Response:', response.status, response.config.url);
    return response.data;
  },
  (error) => {
    console.error('❌ API Error:', error);
    
    let errorMessage = 'An error occurred';
    
    if (error.response) {
      // Server responded with error
      console.error('Error Status:', error.response.status);
      console.error('Error Data:', error.response.data);
      
      errorMessage = error.response.data?.detail || error.response.statusText;
      
      if (error.response.status === 404) {
        errorMessage = `API endpoint not found: ${error.config.url}. Check if backend is running and endpoints are correct.`;
      } else if (error.response.status === 500) {
        errorMessage = 'Server error. Check backend console for details.';
      }
    } else if (error.request) {
      // No response received
      errorMessage = 'Cannot connect to backend. Make sure it\'s running on http://localhost:8000';
    }
    
    toast.error(errorMessage);
    return Promise.reject(error);
  }
);

export default api;