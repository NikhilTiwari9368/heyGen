from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import requests
import json

@api_view(['GET'])
def get_account_info(request):
    """Get account information including credit balance"""
    try:
        url = "https://api.heygen.com/v2/user/remaining_quota"
        
        headers = {
            'X-API-KEY': settings.HEYGEN_API_KEY,
        }
        
        print(f"Making request to get account info: {url}")
        
        response = requests.get(url, headers=headers)
        
        print(f"Response status: {response.status_code}")
        print(f"Response text: {response.text}")
        
        if response.status_code == 200:
            account_data = response.json()
            return Response({
                'message': 'Account info retrieved successfully',
                'data': account_data,
                'credit_status': 'sufficient' if account_data.get('data', {}).get('remaining_quota', 0) > 0 else 'insufficient'
            })
        else:
            return Response({
                'error': 'Failed to fetch account information',
                'status_code': response.status_code,
                'details': response.text
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        print(f"Exception occurred: {str(e)}")
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def test_connection(request):
    """Test endpoint to verify API is working"""
    return Response({
        'message': 'Heygen API backend is working!',
        'status': 'success'
    })

@api_view(['GET'])
def test_api_key(request):
    """Test if the API key is valid by making a simple request"""
    try:
        api_key = settings.HEYGEN_API_KEY
        
        if not api_key:
            return Response({
                'error': 'No API key configured'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Test with a simple endpoint
        url = "https://api.heygen.com/v2/user/remaining_quota"
        headers = {
            'X-API-KEY': api_key,
            'Accept': 'application/json'
        }
        
        print(f"Testing API key: {api_key[:15]}...")
        response = requests.get(url, headers=headers)
        
        print(f"API Key Test Response Status: {response.status_code}")
        print(f"API Key Test Response: {response.text}")
        
        if response.status_code == 200:
            return Response({
                'status': 'valid',
                'message': 'API key is valid',
                'data': response.json()
            })
        elif response.status_code == 401:
            return Response({
                'status': 'invalid',
                'message': 'API key is invalid or expired',
                'suggestion': 'Please check your API key in the Heygen dashboard',
                'api_key_prefix': f"{api_key[:15]}...",
                'response_details': response.text
            }, status=status.HTTP_401_UNAUTHORIZED)
        else:
            return Response({
                'status': 'error',
                'message': f'Unexpected response: {response.status_code}',
                'details': response.text
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def create_avatar_video(request):
    """Create a video with avatar using real Heygen API"""
    try:
        # Get data from request
        text = request.data.get('text', '')
        
        if not text:
            return Response({
                'error': 'Text is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Debug: Check if API key is available
        api_key = settings.HEYGEN_API_KEY
        print(f"DEBUG: Using API key: {api_key[:20]}..." if api_key else "DEBUG: No API key!")
        
        if not api_key:
            return Response({
                'error': 'Heygen API key not configured'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # First, let's test the API key with a simple account check
        test_url = "https://api.heygen.com/v2/user/remaining_quota"
        test_headers = {
            'X-API-KEY': api_key,
            'Accept': 'application/json'
        }
        
        print(f"Testing API key with URL: {test_url}")
        test_response = requests.get(test_url, headers=test_headers)
        print(f"API key test - Status: {test_response.status_code}")
        print(f"API key test - Response: {test_response.text}")
        
        if test_response.status_code == 401:
            return Response({
                'error': 'Invalid API Key',
                'error_type': 'AUTHENTICATION_ERROR',
                'message': 'The provided API key is invalid or expired.',
                'suggestion': 'Please check your API key in the Heygen dashboard and update your .env file.',
                'api_key_prefix': f"{api_key[:10]}..." if api_key else "None",
                'test_response': test_response.text
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Real Heygen API endpoint for creating videos
        url = "https://api.heygen.com/v2/video/generate"
        
        headers = {
            'X-API-KEY': api_key,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        # Real Heygen API payload structure
        payload = {
            "video_inputs": [{
                "character": {
                    "type": "avatar",
                    "avatar_id": "Daisy-inskirt-20220818",  # Default public avatar
                    "avatar_style": "normal"
                },
                "voice": {
                    "type": "text",
                    "input_text": text,
                    "voice_id": "1bd001e7e50f421d891986aad5158bc8"  # Default voice
                }
            }],
            "dimension": {
                "width": 1280,
                "height": 720
            },
            "aspect_ratio": "16:9"
        }
        
        print(f"Making request to Heygen API: {url}")
        print(f"Headers: X-API-KEY={api_key[:10]}...")
        print(f"Payload: {payload}")
        
        # Make request to Heygen API
        response = requests.post(url, headers=headers, json=payload)
        
        print(f"Response status: {response.status_code}")
        print(f"Response text: {response.text}")
        
        if response.status_code == 200:
            response_data = response.json()
            
            # Check if the response contains an error even with 200 status
            if response_data.get('data', {}).get('error'):
                error_info = response_data['data']['error']
                error_code = error_info.get('code', 'UNKNOWN_ERROR')
                error_message = error_info.get('message', 'Unknown error occurred')
                
                # Handle specific error types
                if error_code == 'MOVIO_PAYMENT_INSUFFICIENT_CREDIT':
                    return Response({
                        'error': 'Insufficient Credits',
                        'error_type': 'BILLING_ERROR',
                        'error_code': error_code,
                        'message': 'Your Heygen account does not have enough credits to create this video.',
                        'suggestion': 'Please add credits to your Heygen account or upgrade your plan.',
                        'heygen_response': response_data
                    }, status=status.HTTP_402_PAYMENT_REQUIRED)
                else:
                    return Response({
                        'error': 'Video Creation Failed',
                        'error_type': 'API_ERROR',
                        'error_code': error_code,
                        'message': error_message,
                        'heygen_response': response_data
                    }, status=status.HTTP_400_BAD_REQUEST)
            
            return Response(response_data)
        elif response.status_code == 401:
            return Response({
                'error': 'Authentication Failed',
                'error_type': 'AUTHENTICATION_ERROR',
                'message': 'Invalid or expired API key.',
                'suggestion': 'Please verify your API key in the Heygen dashboard and update your .env file.',
                'status_code': response.status_code,
                'heygen_response': response.text
            }, status=status.HTTP_401_UNAUTHORIZED)
        else:
            return Response({
                'error': 'Failed to create video',
                'error_type': 'HTTP_ERROR',
                'status_code': response.status_code,
                'details': response.text,
                'api_key_used': f"{api_key[:10]}..." if api_key else "None"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        print(f"Exception occurred: {str(e)}")
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def get_avatars(request):
    """Get available avatars from Heygen API"""
    try:
        url = "https://api.heygen.com/v2/avatars"
        
        headers = {
            'X-API-KEY': settings.HEYGEN_API_KEY,
        }
        
        print(f"Making request to Heygen API: {url}")
        
        response = requests.get(url, headers=headers)
        
        print(f"Response status: {response.status_code}")
        print(f"Response text: {response.text}")
        
        if response.status_code == 200:
            return Response(response.json())
        else:
            return Response({
                'error': 'Failed to fetch avatars',
                'status_code': response.status_code,
                'details': response.text
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        print(f"Exception occurred: {str(e)}")
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def get_voices(request):
    """Get available voices from real Heygen API"""
    try:
        url = "https://api.heygen.com/v2/voices"
        
        headers = {
            'X-API-KEY': settings.HEYGEN_API_KEY,
        }
        
        print(f"Making request to Heygen API: {url}")
        
        response = requests.get(url, headers=headers)
        
        print(f"Response status: {response.status_code}")
        print(f"Response text: {response.text}")
        
        if response.status_code == 200:
            return Response(response.json())
        else:
            return Response({
                'error': 'Failed to fetch voices',
                'status_code': response.status_code,
                'details': response.text
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        print(f"Exception occurred: {str(e)}")
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def get_video_status(request, video_id):
    """Get video status from Heygen API"""
    try:
        url = f"https://api.heygen.com/v1/video_status.get?video_id={video_id}"
        
        headers = {
            'X-API-KEY': settings.HEYGEN_API_KEY,
        }
        
        print(f"Making request to Heygen API: {url}")
        
        response = requests.get(url, headers=headers)
        
        print(f"Response status: {response.status_code}")
        print(f"Response text: {response.text}")
        
        if response.status_code == 200:
            return Response(response.json())
        else:
            return Response({
                'error': 'Failed to fetch video status',
                'status_code': response.status_code,
                'details': response.text
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        print(f"Exception occurred: {str(e)}")
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def get_video_status(request, video_id):
    """Get video status and download URL from Heygen API"""
    try:
        url = f"https://api.heygen.com/v1/video_status.get?video_id={video_id}"
        
        headers = {
            'X-API-KEY': settings.HEYGEN_API_KEY,
        }
        
        print(f"Making request to Heygen API: {url}")
        
        response = requests.get(url, headers=headers)
        
        print(f"Response status: {response.status_code}")
        print(f"Response text: {response.text}")
        
        if response.status_code == 200:
            return Response(response.json())
        else:
            return Response({
                'error': 'Failed to fetch video status',
                'status_code': response.status_code,
                'details': response.text
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        print(f"Exception occurred: {str(e)}")
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
