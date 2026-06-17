"""
Favorite URLs
"""
from django.urls import path
from .views import (
    FavoriteListView,
    FavoriteDetailView,
    FavoriteCheckView,
    FavoriteToggleView
)

urlpatterns = [
    path('', FavoriteListView.as_view(), name='favorite-list'),
    path('<int:pk>/', FavoriteDetailView.as_view(), name='favorite-detail'),
    path('check/<int:product_id>/', FavoriteCheckView.as_view(), name='favorite-check'),
    path('toggle/<int:product_id>/', FavoriteToggleView.as_view(), name='favorite-toggle'),
]
