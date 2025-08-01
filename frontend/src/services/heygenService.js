import axios from 'axios';

// Base URL for the Django backend
const API_BASE_URL = 'http://localhost:8000/api/heygen';

// Create axios instance with default configuration
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Heygen API service functions
export const heygenService = {
  // Test API connection
  testConnection: async () => {
    try {
      const response = await apiClient.get('/test/');
      return response.data;
    } catch (error) {
      throw new Error(`API connection failed: ${error.message}`);
    }
  },

  // Test API key validity
  testApiKey: async () => {
    try {
      const response = await apiClient.get('/test-api-key/');
      return response.data;
    } catch (error) {
      if (error.response && error.response.data) {
        const errorData = error.response.data;
        throw new Error(`🔐 API Key Invalid: ${errorData.message || 'Please check your API key'}`);
      }
      throw new Error(`API key test failed: ${error.message}`);
    }
  },

  // Get available avatars
  getAvatars: async () => {
    try {
      const response = await apiClient.get('/avatars/');
      return response.data;
    } catch (error) {
      throw new Error(`Failed to fetch avatars: ${error.message}`);
    }
  },

  // Get available voices
  getVoices: async () => {
    try {
      const response = await apiClient.get('/voices/');
      return response.data;
    } catch (error) {
      throw new Error(`Failed to fetch voices: ${error.message}`);
    }
  },

  // Get account information and credit balance
  getAccountInfo: async () => {
    try {
      const response = await apiClient.get('/account/');
      return response.data;
    } catch (error) {
      throw new Error(`Failed to fetch account info: ${error.message}`);
    }
  },

  // Create avatar video
  createVideo: async (videoData) => {
    try {
      const response = await apiClient.post('/create-video/', videoData);
      return response.data;
    } catch (error) {
      // Handle different types of errors
      if (error.response) {
        const errorData = error.response.data;
        
        // Handle specific error types
        if (errorData.error_type === 'AUTHENTICATION_ERROR') {
          throw new Error(`🔐 ${errorData.error}: ${errorData.message} ${errorData.suggestion || ''}`);
        } else if (errorData.error_type === 'BILLING_ERROR') {
          throw new Error(`💳 ${errorData.error}: ${errorData.message} ${errorData.suggestion || ''}`);
        } else if (errorData.error_type === 'API_ERROR') {
          throw new Error(`⚠️ ${errorData.error}: ${errorData.message}`);
        } else if (errorData.error_type === 'HTTP_ERROR') {
          throw new Error(`🔧 ${errorData.error}: Status ${errorData.status_code}`);
        } else {
          throw new Error(`❌ ${errorData.error || 'Unknown error occurred'}`);
        }
      } else {
        throw new Error(`🌐 Network error: ${error.message}`);
      }
    }
  },
};

export default heygenService;
