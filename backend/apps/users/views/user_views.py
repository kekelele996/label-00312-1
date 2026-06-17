"""
User views
"""
import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from utils.response import ApiResponse
from ..serializers import (
    UserSerializer, 
    UserUpdateSerializer, 
    UserProfileSerializer,
    UserProfileUpdateSerializer,
    ChangePasswordSerializer
)

logger = logging.getLogger('apps')


class CurrentUserView(APIView):
    """
    Get/Update current user info
    """
    def get(self, request):
        serializer = UserSerializer(request.user)
        return ApiResponse.success(data=serializer.data)

    def put(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            logger.info(f'用户信息更新: {request.user.username}')
            return ApiResponse.success(
                data=UserSerializer(request.user).data,
                message='更新成功'
            )
        return ApiResponse.error(
            message='更新失败',
            errors=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )


class UserProfileView(APIView):
    """
    Get/Update user profile
    """
    def get(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile)
        return ApiResponse.success(data=serializer.data)

    def put(self, request):
        profile = request.user.profile
        serializer = UserProfileUpdateSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            logger.info(f'用户资料更新: {request.user.username}')
            return ApiResponse.success(
                data=serializer.data,
                message='更新成功'
            )
        return ApiResponse.error(
            message='更新失败',
            errors=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )


class ChangePasswordView(APIView):
    """
    Change user password
    """
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            if not user.check_password(serializer.validated_data['old_password']):
                return ApiResponse.error(
                    message='原密码错误',
                    status_code=status.HTTP_400_BAD_REQUEST
                )
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            logger.info(f'用户密码修改: {user.username}')
            return ApiResponse.success(message='密码修改成功')
        return ApiResponse.error(
            message='密码修改失败',
            errors=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )


class AvatarUploadView(APIView):
    """
    Upload user avatar
    """
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return ApiResponse.error(
                message='请选择文件',
                status_code=status.HTTP_400_BAD_REQUEST
            )

        # Validate file type
        allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
        if file.content_type not in allowed_types:
            return ApiResponse.error(
                message='只支持 JPG、PNG、GIF、WebP 格式',
                status_code=status.HTTP_400_BAD_REQUEST
            )

        # Validate file size (max 5MB)
        if file.size > 5 * 1024 * 1024:
            return ApiResponse.error(
                message='文件大小不能超过5MB',
                status_code=status.HTTP_400_BAD_REQUEST
            )

        # Save file
        import os
        import uuid
        from django.conf import settings

        ext = os.path.splitext(file.name)[1]
        filename = f'{uuid.uuid4().hex}{ext}'
        filepath = os.path.join('avatars', filename)
        full_path = os.path.join(settings.MEDIA_ROOT, filepath)

        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        with open(full_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)

        # Update user avatar
        avatar_url = f'{settings.MEDIA_URL}{filepath}'
        request.user.avatar = avatar_url
        request.user.save(update_fields=['avatar'])

        logger.info(f'用户头像上传: {request.user.username}')
        return ApiResponse.success(
            data={'avatar': avatar_url},
            message='上传成功'
        )
