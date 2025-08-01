from django.urls import path
from . import views

urlpatterns = [
    path('test/', views.test_connection, name='test_connection'),
    path('test-api-key/', views.test_api_key, name='test_api_key'),
    path('create-video/', views.create_avatar_video, name='create_avatar_video'),
    path('avatars/', views.get_avatars, name='get_avatars'),
    path('voices/', views.get_voices, name='get_voices'),
    path('video-status/<str:video_id>/', views.get_video_status, name='get_video_status'),
    path('account/', views.get_account_info, name='get_account_info'),
]
