"""
Product views
"""
import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from django.db.models import Q
from utils.response import ApiResponse
from utils.pagination import StandardPagination
from utils.ip import get_client_ip
from .models import WiFiProduct
from .serializers import (
    WiFiProductListSerializer,
    WiFiProductDetailSerializer,
    WiFiProductCreateSerializer
)

logger = logging.getLogger('apps')


class ProductListView(APIView):
    """
    Get product list
    """
    permission_classes = [AllowAny]

    def get(self, request):
        queryset = WiFiProduct.objects.filter(status=WiFiProduct.Status.ONLINE)
        
        # Filters
        brand = request.query_params.get('brand')
        wifi_standard = request.query_params.get('wifi_standard')
        frequency_band = request.query_params.get('frequency_band')
        has_mesh = request.query_params.get('has_mesh')
        has_wifi6 = request.query_params.get('has_wifi6')
        min_price = request.query_params.get('min_price')
        max_price = request.query_params.get('max_price')
        
        if brand:
            queryset = queryset.filter(brand=brand)
        if wifi_standard:
            queryset = queryset.filter(wifi_standard=wifi_standard)
        if frequency_band:
            queryset = queryset.filter(frequency_band=frequency_band)
        if has_mesh is not None:
            queryset = queryset.filter(has_mesh=has_mesh.lower() == 'true')
        if has_wifi6 is not None:
            queryset = queryset.filter(has_wifi6=has_wifi6.lower() == 'true')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        # Ordering
        ordering = request.query_params.get('ordering', '-sort_order')
        if ordering in ['price', '-price', 'rating', '-rating', 'review_count', '-review_count']:
            queryset = queryset.order_by(ordering)
        
        # Pagination
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = WiFiProductListSerializer(page, many=True)
        
        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )


class ProductDetailView(APIView):
    """
    Get product detail
    """
    permission_classes = [AllowAny]

    def get(self, request, pk):
        try:
            product = WiFiProduct.objects.get(pk=pk)
        except WiFiProduct.DoesNotExist:
            return ApiResponse.error(
                message='产品不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )

        if request.user.is_authenticated:
            from apps.browse_history.models import BrowseHistory
            ip_address = get_client_ip(request)
            BrowseHistory.add_history(request.user, product, ip_address)
            logger.info(f'用户浏览产品: user={request.user.username}, product_id={pk}')

        serializer = WiFiProductDetailSerializer(product, context={'request': request})
        return ApiResponse.success(data=serializer.data)


class ProductSearchView(APIView):
    """
    Search products
    """
    permission_classes = [AllowAny]

    def get(self, request):
        keyword = request.query_params.get('keyword', '')
        if not keyword:
            return ApiResponse.error(
                message='请输入搜索关键词',
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = WiFiProduct.objects.filter(
            status=WiFiProduct.Status.ONLINE
        ).filter(
            Q(name__icontains=keyword) |
            Q(brand__icontains=keyword) |
            Q(model__icontains=keyword) |
            Q(description__icontains=keyword)
        )
        
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = WiFiProductListSerializer(page, many=True)
        
        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )


class ProductRecommendView(APIView):
    """
    Get recommended products
    """
    permission_classes = [AllowAny]

    def get(self, request):
        # Get top rated products
        queryset = WiFiProduct.objects.filter(
            status=WiFiProduct.Status.ONLINE
        ).order_by('-rating', '-review_count')[:10]
        
        serializer = WiFiProductListSerializer(queryset, many=True)
        return ApiResponse.success(data=serializer.data)


class ProductBrandsView(APIView):
    """
    Get all brands
    """
    permission_classes = [AllowAny]

    def get(self, request):
        brands = WiFiProduct.objects.filter(
            status=WiFiProduct.Status.ONLINE
        ).values_list('brand', flat=True).distinct()
        
        return ApiResponse.success(data=list(brands))


# Admin views
class AdminProductListView(APIView):
    """
    Admin: Get all products
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        queryset = WiFiProduct.objects.all()
        
        # Filters
        status_filter = request.query_params.get('status')
        keyword = request.query_params.get('keyword')
        
        if status_filter is not None:
            queryset = queryset.filter(status=status_filter)
        if keyword:
            queryset = queryset.filter(
                Q(name__icontains=keyword) |
                Q(brand__icontains=keyword) |
                Q(model__icontains=keyword)
            )
        
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = WiFiProductListSerializer(page, many=True)
        
        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )

    def post(self, request):
        serializer = WiFiProductCreateSerializer(data=request.data)
        if serializer.is_valid():
            product = serializer.save()
            logger.info(f'管理员创建产品: {product.name}')
            return ApiResponse.success(
                data=WiFiProductDetailSerializer(product).data,
                message='创建成功',
                status_code=status.HTTP_201_CREATED
            )
        return ApiResponse.error(
            message='创建失败',
            errors=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )


class AdminProductDetailView(APIView):
    """
    Admin: Update/Delete product
    """
    permission_classes = [IsAdminUser]

    def get(self, request, pk):
        try:
            product = WiFiProduct.all_objects.get(pk=pk)
        except WiFiProduct.DoesNotExist:
            return ApiResponse.error(
                message='产品不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        serializer = WiFiProductDetailSerializer(product)
        return ApiResponse.success(data=serializer.data)

    def put(self, request, pk):
        try:
            product = WiFiProduct.all_objects.get(pk=pk)
        except WiFiProduct.DoesNotExist:
            return ApiResponse.error(
                message='产品不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        serializer = WiFiProductCreateSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            product = serializer.save()
            logger.info(f'管理员更新产品: {product.name}')
            return ApiResponse.success(
                data=WiFiProductDetailSerializer(product).data,
                message='更新成功'
            )
        return ApiResponse.error(
            message='更新失败',
            errors=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, pk):
        try:
            product = WiFiProduct.all_objects.get(pk=pk)
        except WiFiProduct.DoesNotExist:
            return ApiResponse.error(
                message='产品不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        product.delete()  # Soft delete
        logger.info(f'管理员删除产品: {product.name}')
        return ApiResponse.success(message='删除成功')
