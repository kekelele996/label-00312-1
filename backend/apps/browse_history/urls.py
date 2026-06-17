"""
Browse history URLs
"""
from django.urls import path
from .views import (
    BrowseHistoryListView,
    BrowseHistoryDetailView,
    AdminBrowseHistoryListView
)

urlpatterns = [
    path('', BrowseHistoryListView.as_view(), name='browse-history-list'),
    path('<int:pk>/', BrowseHistoryDetailView.as_view(), name='browse-history-detail'),
    path('admin/', AdminBrowseHistoryListView.as_view(), name='admin-browse-history-list'),
]
