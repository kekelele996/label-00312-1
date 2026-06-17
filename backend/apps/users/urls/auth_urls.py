"""
Authentication URLs
"""
from django.urls import path
from ..views.auth_views import (
    RegisterView,
    LoginView,
    LogoutView,
    RefreshTokenView,
    WxLoginView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('refresh/', RefreshTokenView.as_view(), name='refresh'),
    path('wx-login/', WxLoginView.as_view(), name='wx-login'),
]
