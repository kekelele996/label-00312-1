"""
Browsing History views
"""
import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from django.db.models import Q
from utils.response import ApiResponse
from utils.pagination import StandardPagination
from .models import BrowsingHistory
from .serializers import BrowsingHistorySerializer

logger = logging.getLogger('apps')


class BrowsingHistoryListView(APIView):
    """
    Get user browsing history list
    """
    def get(self, request):
        queryset = BrowsingHistory.objects.filter(
            user=request.user
        ).select_related('product').order_by('-viewed_at')

        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = BrowsingHistorySerializer(page, many=True)

        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )


class BrowsingHistoryDeleteView(APIView):
    """
    Delete browsing history record
    """
    def delete(self, request, pk):
        try:
            history = BrowsingHistory.objects.get(pk=pk, user=request.user)
        except BrowsingHistory.DoesNotExist:
            return ApiResponse.error(
                message='记录不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )

        history.delete()
        logger.info(f'用户删除浏览记录: user={request.user.username}, history_id={pk}')
        return ApiResponse.success(message='删除成功')


class BrowsingHistoryClearView(APIView):
    """
    Clear all browsing history for current user
    """
    def delete(self, request):
        count, _ = BrowsingHistory.objects.filter(user=request.user).delete()
        logger.info(f'用户清空浏览记录: user={request.user.username}, count={count}')
        return ApiResponse.success(message=f'已清空 {count} 条记录')


class AdminBrowsingHistoryListView(APIView):
    """
    Admin: Get all browsing history
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        queryset = BrowsingHistory.objects.select_related('user', 'product')

        username = request.query_params.get('username')
        product_name = request.query_params.get('product_name')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        if username:
            queryset = queryset.filter(user__username__icontains=username)
        if product_name:
            queryset = queryset.filter(
                Q(product__name__icontains=product_name) |
                Q(product__brand__icontains=product_name) |
                Q(product__model__icontains=product_name)
            )
        if start_date:
            queryset = queryset.filter(viewed_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(viewed_at__date__lte=end_date)

        queryset = queryset.order_by('-viewed_at')

        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = BrowsingHistorySerializer(page, many=True)

        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )
