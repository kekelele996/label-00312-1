"""
Product URLs
"""
from django.urls import path
from .views import (
    ProductListView,
    ProductDetailView,
    ProductSearchView,
    ProductRecommendView,
    ProductBrandsView,
    AdminProductListView,
    AdminProductDetailView
)

urlpatterns = [
    # Public APIs
    path('', ProductListView.as_view(), name='product-list'),
    path('search/', ProductSearchView.as_view(), name='product-search'),
    path('recommend/', ProductRecommendView.as_view(), name='product-recommend'),
    path('brands/', ProductBrandsView.as_view(), name='product-brands'),
    path('<int:pk>/', ProductDetailView.as_view(), name='product-detail'),
    
    # Admin APIs
    path('admin/', AdminProductListView.as_view(), name='admin-product-list'),
    path('admin/<int:pk>/', AdminProductDetailView.as_view(), name='admin-product-detail'),
]
