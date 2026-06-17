"""
Browse history URLs
"""
from django.urls import path
from .views import (
    BrowseHistoryListView,
    BrowseHistoryClearView,
    BrowseHistoryDeleteView,
    AdminBrowseHistoryListView
)

urlpatterns = [
    path('', BrowseHistoryListView.as_view(), name='browse-history-list'),
    path('clear/', BrowseHistoryClearView.as_view(), name='browse-history-clear'),
    path('<int:pk>/', BrowseHistoryDeleteView.as_view(), name='browse-history-delete'),
    path('admin/', AdminBrowseHistoryListView.as_view(), name='admin-browse-history-list'),
]
