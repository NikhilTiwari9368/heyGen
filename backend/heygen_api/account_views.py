from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import requests

@api_view(['GET'])
def get_account_info(request):
    """Get account information including credit balance"""
    try:
        url = "https://api.heygen.com/v1/user/remaining_quota"
        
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
