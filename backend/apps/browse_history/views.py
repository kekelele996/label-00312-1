"""
Browse history views
"""
import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from utils.response import ApiResponse
from utils.pagination import StandardPagination
from .models import BrowseHistory
from .serializers import BrowseHistorySerializer, BrowseHistoryAdminSerializer

logger = logging.getLogger('apps')


class BrowseHistoryListView(APIView):
    """
    Get current user's browse history
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = BrowseHistory.objects.filter(
            user=request.user
        ).select_related('product')

        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = BrowseHistorySerializer(page, many=True)

        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )


class BrowseHistoryClearView(APIView):
    """
    Clear current user's browse history
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        count, _ = BrowseHistory.objects.filter(user=request.user).delete()
        logger.info(f'用户清除浏览足迹: user={request.user.username}, count={count}')
        return ApiResponse.success(message='浏览足迹已清空')


class BrowseHistoryDeleteView(APIView):
    """
    Delete a single browse history record
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            history = BrowseHistory.objects.get(pk=pk, user=request.user)
        except BrowseHistory.DoesNotExist:
            return ApiResponse.error(
                message='记录不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )

        history.delete()
        return ApiResponse.success(message='删除成功')


class AdminBrowseHistoryListView(APIView):
    """
    Admin: Get all browse history
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        queryset = BrowseHistory.objects.all().select_related('user', 'product')

        keyword = request.query_params.get('keyword')
        if keyword:
            from django.db.models import Q
            queryset = queryset.filter(
                Q(user__username__icontains=keyword) |
                Q(product__name__icontains=keyword)
            )

        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = BrowseHistoryAdminSerializer(page, many=True)

        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )
