<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# AI Assistant - Heygen Integration Project

This is a full-stack application with a React frontend and Django backend for integrating with the Heygen API to create AI avatar videos.

## Project Structure
- `/frontend/` - React application built with Vite
- `/backend/` - Django REST API with Heygen integration

## Key Technologies
- **Frontend**: React 19, Vite, Axios for API calls
- **Backend**: Django 5.1, Django REST Framework, CORS support
- **Integration**: Heygen API for avatar video creation

## Development Guidelines
- Use functional components with hooks in React
- Follow Django REST Framework conventions for API endpoints
- Maintain proper error handling in both frontend and backend
- Use environment variables for sensitive data like API keys
- Follow responsive design principles for the UI

## API Integration Notes
- All Heygen API calls should go through the Django backend
- Frontend communicates with backend via REST APIs
- CORS is configured to allow frontend-backend communication
- API key management is handled securely through environment variables
