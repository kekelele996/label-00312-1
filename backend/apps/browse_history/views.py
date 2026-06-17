"""
Browse history views
"""
import logging
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.db.models import Q
from utils.response import ApiResponse
from utils.pagination import StandardPagination
from .models import BrowseHistory
from .serializers import BrowseHistorySerializer

logger = logging.getLogger('apps')


class BrowseHistoryListView(APIView):
    """
    Get user browse history list
    Sorted by viewed_at in reverse order, each product appears only once (most recent)
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = BrowseHistory.objects.filter(
            user=request.user
        ).select_related('product').order_by('-viewed_at')

        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = BrowseHistorySerializer(page, many=True)

        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )

    def delete(self, request):
        """
        Clear all browse history for the current user
        """
        count, _ = BrowseHistory.objects.filter(user=request.user).delete()
        logger.info(f'用户清空浏览历史: user={request.user.username}, count={count}')
        return ApiResponse.success(message='清空成功', data={'count': count})


class BrowseHistoryDetailView(APIView):
    """
    Delete a single browse history record
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            history = BrowseHistory.objects.get(pk=pk, user=request.user)
        except BrowseHistory.DoesNotExist:
            return ApiResponse.error(
                message='浏览记录不存在',
                status_code=404
            )

        product_name = history.product.name
        history.delete()

        logger.info(f'用户删除浏览记录: user={request.user.username}, product={product_name}')
        return ApiResponse.success(message='删除成功')


# Admin views
class AdminBrowseHistoryListView(APIView):
    """
    Admin: Get all browse history
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        queryset = BrowseHistory.objects.all().select_related('user', 'product')

        user_id = request.query_params.get('user_id')
        product_id = request.query_params.get('product_id')
        keyword = request.query_params.get('keyword')

        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        if keyword:
            queryset = queryset.filter(
                Q(user__username__icontains=keyword) |
                Q(product__name__icontains=keyword) |
                Q(product__brand__icontains=keyword)
            )

        queryset = queryset.order_by('-viewed_at')

        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = BrowseHistorySerializer(page, many=True)

        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )
