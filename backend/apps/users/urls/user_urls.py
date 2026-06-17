"""
User URLs
"""
from django.urls import path
from ..views.user_views import (
    CurrentUserView,
    UserProfileView,
    ChangePasswordView,
    AvatarUploadView
)

urlpatterns = [
    path('me/', CurrentUserView.as_view(), name='current-user'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('password/', ChangePasswordView.as_view(), name='change-password'),
    path('avatar/', AvatarUploadView.as_view(), name='upload-avatar'),
]
