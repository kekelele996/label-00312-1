"""
Browsing History URLs
"""
from django.urls import path
from .views import (
    BrowsingHistoryListView,
    BrowsingHistoryDeleteView,
    BrowsingHistoryClearView,
    AdminBrowsingHistoryListView
)

urlpatterns = [
    path('', BrowsingHistoryListView.as_view(), name='browsing-history-list'),
    path('<int:pk>/', BrowsingHistoryDeleteView.as_view(), name='browsing-history-delete'),
    path('clear/', BrowsingHistoryClearView.as_view(), name='browsing-history-clear'),
    path('admin/', AdminBrowsingHistoryListView.as_view(), name='admin-browsing-history-list'),
]
