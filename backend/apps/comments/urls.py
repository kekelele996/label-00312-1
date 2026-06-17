"""
Comment URLs
"""
from django.urls import path
from .views import (
    CommentListView,
    CommentDetailView,
    CommentLikeView,
    MyCommentsView,
    ProductCommentsView,
    AdminCommentListView,
    AdminCommentStatusView
)

urlpatterns = [
    # Public/User APIs
    path('', CommentListView.as_view(), name='comment-list'),
    path('my/', MyCommentsView.as_view(), name='my-comments'),
    path('product/<int:product_id>/', ProductCommentsView.as_view(), name='product-comments'),
    path('<int:pk>/', CommentDetailView.as_view(), name='comment-detail'),
    path('<int:pk>/like/', CommentLikeView.as_view(), name='comment-like'),
    
    # Admin APIs
    path('admin/', AdminCommentListView.as_view(), name='admin-comment-list'),
    path('admin/<int:pk>/status/', AdminCommentStatusView.as_view(), name='admin-comment-status'),
]
