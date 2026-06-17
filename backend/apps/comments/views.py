"""
Comment views
"""
import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from utils.response import ApiResponse
from utils.pagination import StandardPagination
from utils.ip import get_client_ip
from .models import Comment, CommentLike
from .serializers import (
    CommentSerializer,
    CommentDetailSerializer,
    CommentCreateSerializer,
    CommentUpdateSerializer,
    ProductCommentSerializer
)

logger = logging.getLogger('apps')


class CommentListView(APIView):
    """
    Get comments / Create comment
    """
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]

    def get(self, request):
        queryset = Comment.objects.filter(
            status=Comment.Status.APPROVED,
            parent__isnull=True
        ).select_related('user', 'user__profile', 'product')
        
        # Filter by product
        product_id = request.query_params.get('product_id')
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        
        # Filter by rating
        rating = request.query_params.get('rating')
        if rating:
            queryset = queryset.filter(rating=rating)
        
        # Ordering
        ordering = request.query_params.get('ordering', '-created_at')
        if ordering in ['created_at', '-created_at', 'like_count', '-like_count', 'rating', '-rating']:
            queryset = queryset.order_by(ordering)
        
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = CommentDetailSerializer(page, many=True, context={'request': request})
        
        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )

    def post(self, request):
        serializer = CommentCreateSerializer(data=request.data)
        if serializer.is_valid():
            # 获取客户端 IP 并保存到评论
            client_ip = get_client_ip(request)
            comment = serializer.save(user=request.user, ip_address=client_ip)
            logger.info(f'用户发表评论: user={request.user.username}, product_id={comment.product_id}, IP={client_ip}')
            return ApiResponse.success(
                data=CommentSerializer(comment, context={'request': request}).data,
                message='评论成功',
                status_code=status.HTTP_201_CREATED
            )
        return ApiResponse.error(
            message='评论失败',
            errors=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )


class CommentDetailView(APIView):
    """
    Get/Update/Delete comment
    """
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]

    def get(self, request, pk):
        try:
            comment = Comment.objects.select_related(
                'user', 'user__profile', 'product'
            ).get(pk=pk)
        except Comment.DoesNotExist:
            return ApiResponse.error(
                message='评论不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        serializer = CommentDetailSerializer(comment, context={'request': request})
        return ApiResponse.success(data=serializer.data)

    def put(self, request, pk):
        try:
            comment = Comment.objects.get(pk=pk, user=request.user)
        except Comment.DoesNotExist:
            return ApiResponse.error(
                message='评论不存在或无权限修改',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        serializer = CommentUpdateSerializer(comment, data=request.data, partial=True)
        if serializer.is_valid():
            comment = serializer.save()
            logger.info(f'用户更新评论: user={request.user.username}, comment_id={pk}')
            return ApiResponse.success(
                data=CommentSerializer(comment, context={'request': request}).data,
                message='更新成功'
            )
        return ApiResponse.error(
            message='更新失败',
            errors=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )

    def delete(self, request, pk):
        try:
            comment = Comment.objects.get(pk=pk, user=request.user)
        except Comment.DoesNotExist:
            return ApiResponse.error(
                message='评论不存在或无权限删除',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        comment.delete()  # Soft delete
        logger.info(f'用户删除评论: user={request.user.username}, comment_id={pk}')
        return ApiResponse.success(message='删除成功')


class CommentLikeView(APIView):
    """
    Like/Unlike comment
    """
    def post(self, request, pk):
        try:
            comment = Comment.objects.get(pk=pk, status=Comment.Status.APPROVED)
        except Comment.DoesNotExist:
            return ApiResponse.error(
                message='评论不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        like = CommentLike.objects.filter(user=request.user, comment=comment).first()
        
        if like:
            like.delete()
            logger.info(f'用户取消点赞: user={request.user.username}, comment_id={pk}')
            return ApiResponse.success(
                data={'is_liked': False, 'like_count': comment.like_count},
                message='取消点赞成功'
            )
        else:
            CommentLike.objects.create(user=request.user, comment=comment)
            comment.refresh_from_db()
            logger.info(f'用户点赞评论: user={request.user.username}, comment_id={pk}')
            return ApiResponse.success(
                data={'is_liked': True, 'like_count': comment.like_count},
                message='点赞成功'
            )


class MyCommentsView(APIView):
    """
    Get current user's comments
    """
    def get(self, request):
        queryset = Comment.objects.filter(
            user=request.user
        ).select_related('product')
        
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = CommentSerializer(page, many=True, context={'request': request})
        
        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )


class ProductCommentsView(APIView):
    """
    Get product comments (for product detail page)
    """
    permission_classes = [AllowAny]

    def get(self, request, product_id):
        queryset = Comment.objects.filter(
            product_id=product_id,
            status=Comment.Status.APPROVED,
            parent__isnull=True
        ).select_related('user', 'user__profile')
        
        # Get statistics
        total_count = queryset.count()
        rating_stats = {}
        for i in range(1, 6):
            rating_stats[str(i)] = queryset.filter(rating=i).count()
        
        # Ordering
        ordering = request.query_params.get('ordering', '-created_at')
        if ordering in ['created_at', '-created_at', 'like_count', '-like_count', 'rating', '-rating']:
            queryset = queryset.order_by(ordering)
        
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = ProductCommentSerializer(page, many=True, context={'request': request})
        
        data = paginator.get_paginated_data(serializer.data)
        data['statistics'] = {
            'total': total_count,
            'ratings': rating_stats
        }
        
        return ApiResponse.success(data=data)


# Admin views
class AdminCommentListView(APIView):
    """
    Admin: Get all comments
    """
    permission_classes = [IsAdminUser]

    def get(self, request):
        queryset = Comment.all_objects.select_related('user', 'product')
        
        # Filters
        status_filter = request.query_params.get('status')
        product_id = request.query_params.get('product_id')
        keyword = request.query_params.get('keyword')
        
        if status_filter is not None:
            queryset = queryset.filter(status=status_filter)
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        if keyword:
            queryset = queryset.filter(content__icontains=keyword)
        
        paginator = StandardPagination()
        page = paginator.paginate_queryset(queryset, request)
        serializer = CommentSerializer(page, many=True, context={'request': request})
        
        return ApiResponse.success(
            data=paginator.get_paginated_data(serializer.data)
        )


class AdminCommentStatusView(APIView):
    """
    Admin: Update comment status
    """
    permission_classes = [IsAdminUser]

    def put(self, request, pk):
        try:
            comment = Comment.all_objects.get(pk=pk)
        except Comment.DoesNotExist:
            return ApiResponse.error(
                message='评论不存在',
                status_code=status.HTTP_404_NOT_FOUND
            )
        
        new_status = request.data.get('status')
        if new_status is None:
            return ApiResponse.error(
                message='请提供状态值',
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        if new_status not in [s.value for s in Comment.Status]:
            return ApiResponse.error(
                message='无效的状态值',
                status_code=status.HTTP_400_BAD_REQUEST
            )
        
        comment.status = new_status
        comment.save(update_fields=['status'])
        
        logger.info(f'管理员更新评论状态: comment_id={pk}, status={new_status}')
        return ApiResponse.success(message='状态更新成功')
