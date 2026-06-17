"""
Browse History views
"""
import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from utils.response import ApiResponse
from utils.pagination import StandardPagination
from .models import BrowseHistory
from .serializers import BrowseHistorySerializer

logger = logging.getLogger('apps')


class BrowseHistoryListView(APIView):
    """
    Get user browse history list
    Distinct products, ordered by latest browse time desc
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = BrowseHistory.get_user_history(request.user)

        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = BrowseHistorySerializer(page, many=True)

        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )

    def delete(self, request):
        """
        Clear all browse history for current user
        """
        BrowseHistory.objects.filter(user=request.user).delete()
        logger.info(f'用户清空浏览历史: user={request.user.username}')
        return ApiResponse.success(message='清空成功')


class BrowseHistoryDetailView(APIView):
    """
    Delete single browse history record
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
        logger.info(f'用户删除浏览历史记录: user={request.user.username}, history_id={pk}')
        return ApiResponse.success(message='删除成功')


class AdminBrowseHistoryListView(APIView):
    """
    Admin: Get all browse histories
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        queryset = BrowseHistory.objects.select_related('user', 'product').all()

        user_id = request.query_params.get('user_id')
        product_id = request.query_params.get('product_id')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)

        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)

        data = []
        for item in page:
            data.append({
                'id': item.id,
                'user_id': item.user_id,
                'username': item.user.username,
                'product_id': item.product_id,
                'product_name': item.product.name,
                'ip_address': item.ip_address,
                'created_at': item.created_at
            })

        return ApiResponse.success(
            data=paginator.get_paginated_data(data)
        )
