"""
Favorite views
"""
import logging
from rest_framework import status
from rest_framework.views import APIView
from utils.response import ApiResponse
from utils.pagination import StandardPagination
from .models import Favorite
from .serializers import FavoriteSerializer, FavoriteCreateSerializer

logger = logging.getLogger('apps')


class FavoriteListView(APIView):
    """
    Get user favorites / Add favorite
    """
    def get(self, request):
        queryset = Favorite.objects.filter(user=request.user).select_related('product')
        
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = FavoriteSerializer(page, many=True)
        
        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )

    def post(self, request):
        serializer = FavoriteCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return ApiResponse.error(
                message='参数错误',
                errors=serializer.errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        product_id = serializer.validated_data['product_id']
        
        # Check if already favorited
        if Favorite.objects.filter(user=request.user, product_id=product_id).exists():
            return ApiResponse.error(
                message='已经收藏过了',
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        favorite = Favorite.objects.create(
            user=request.user,
            product_id=product_id
        )
        
        logger.info(f'用户收藏产品: user={request.user.username}, product_id={product_id}')
        return ApiResponse.success(
            data={'id': favorite.id},
            message='收藏成功',
            status_code=status.HTTP_201_CREATED
        )


class FavoriteDetailView(APIView):
    """
    Delete favorite
    """
    def delete(self, request, pk):
        try:
            favorite = Favorite.objects.get(pk=pk, user=request.user)
        except Favorite.DoesNotExist:
            return ApiResponse.error(
                message='收藏不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        product_name = favorite.product.name
        favorite.delete()
        
        logger.info(f'用户取消收藏: user={request.user.username}, product={product_name}')
        return ApiResponse.success(message='取消收藏成功')


class FavoriteCheckView(APIView):
    """
    Check if product is favorited
    """
    def get(self, request, product_id):
        is_favorited = Favorite.objects.filter(
            user=request.user, 
            product_id=product_id
        ).exists()
        
        favorite_id = None
        if is_favorited:
            favorite = Favorite.objects.filter(
                user=request.user, 
                product_id=product_id
            ).first()
            favorite_id = favorite.id if favorite else None
        
        return ApiResponse.success(
            data={
                'is_favorited': is_favorited,
                'favorite_id': favorite_id
            }
        )


class FavoriteToggleView(APIView):
    """
    Toggle favorite status
    """
    def post(self, request, product_id):
        from apps.products.models import WiFiProduct
        
        if not WiFiProduct.objects.filter(pk=product_id).exists():
            return ApiResponse.error(
                message='产品不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        favorite = Favorite.objects.filter(
            user=request.user, 
            product_id=product_id
        ).first()
        
        if favorite:
            favorite.delete()
            logger.info(f'用户取消收藏: user={request.user.username}, product_id={product_id}')
            return ApiResponse.success(
                data={'is_favorited': False},
                message='取消收藏成功'
            )
        else:
            favorite = Favorite.objects.create(
                user=request.user,
                product_id=product_id
            )
            logger.info(f'用户收藏产品: user={request.user.username}, product_id={product_id}')
            return ApiResponse.success(
                data={'is_favorited': True, 'favorite_id': favorite.id},
                message='收藏成功'
            )
