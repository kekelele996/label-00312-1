"""
Authentication views
"""
import logging
import requests
from django.conf import settings
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from utils.response import ApiResponse
from utils.ip import get_client_ip
from ..serializers import UserRegisterSerializer, UserLoginSerializer, WxLoginSerializer
from ..models import User, UserLoginLog

logger = logging.getLogger('apps')


class RegisterView(APIView):
    """
    User registration
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            logger.info(f'用户注册成功: {user.username}')
            return ApiResponse.success(
                data={'id': user.id, 'username': user.username},
                message='注册成功'
            )
        return ApiResponse.error(
            message='注册失败',
            errors=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )


class LoginView(APIView):
    """
    User login
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            
            # 记录登录 IP
            client_ip = get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]
            user.last_login_ip = client_ip
            user.save(update_fields=['last_login_ip'])
            UserLoginLog.objects.create(
                user=user,
                ip_address=client_ip,
                user_agent=user_agent
            )
            
            logger.info(f'用户登录成功: {user.username}, IP: {client_ip}')
            return ApiResponse.success(
                data={
                    'access_token': str(refresh.access_token),
                    'refresh_token': str(refresh),
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'avatar': user.avatar,
                        'is_staff': user.is_staff,
                    }
                },
                message='登录成功'
            )
        return ApiResponse.error(
            message='登录失败',
            errors=serializer.errors,
            status_code=status.HTTP_400_BAD_REQUEST
        )


class LogoutView(APIView):
    """
    User logout
    """
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            logger.info(f'用户登出: {request.user.username}')
            return ApiResponse.success(message='登出成功')
        except Exception as e:
            logger.error(f'登出失败: {str(e)}')
            return ApiResponse.success(message='登出成功')


class RefreshTokenView(APIView):
    """
    Refresh access token
    """
    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.data.get('refresh_token')
        if not refresh_token:
            return ApiResponse.error(
                message='refresh_token不能为空',
                status_code=status.HTTP_400_BAD_REQUEST
            )
        try:
            refresh = RefreshToken(refresh_token)
            return ApiResponse.success(
                data={
                    'access_token': str(refresh.access_token),
                    'refresh_token': str(refresh),
                },
                message='刷新成功'
            )
        except Exception as e:
            logger.error(f'Token刷新失败: {str(e)}')
            return ApiResponse.error(
                message='Token已过期，请重新登录',
                status_code=status.HTTP_401_UNAUTHORIZED
            )


class WxLoginView(APIView):
    """
    WeChat mini program login
    """
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = WxLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return ApiResponse.error(
                message='参数错误',
                errors=serializer.errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )

        code = serializer.validated_data['code']
        nickname = serializer.validated_data.get('nickname', '')
        avatar = serializer.validated_data.get('avatar', '')

        # Get openid from WeChat
        wx_url = 'https://api.weixin.qq.com/sns/jscode2session'
        params = {
            'appid': settings.WX_APP_ID,
            'secret': settings.WX_APP_SECRET,
            'js_code': code,
            'grant_type': 'authorization_code'
        }

        try:
            response = requests.get(wx_url, params=params, timeout=10)
            wx_data = response.json()
        except Exception as e:
            logger.error(f'微信登录请求失败: {str(e)}')
            return ApiResponse.error(
                message='微信服务请求失败',
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        if 'errcode' in wx_data and wx_data['errcode'] != 0:
            logger.error(f'微信登录失败: {wx_data}')
            return ApiResponse.error(
                message=f'微信登录失败: {wx_data.get("errmsg", "未知错误")}',
                status_code=status.HTTP_400_BAD_REQUEST
            )

        openid = wx_data.get('openid')
        unionid = wx_data.get('unionid')

        # Find or create user
        user = User.objects.filter(openid=openid).first()
        if not user:
            # Create new user
            username = f'wx_{openid[:16]}'
            user = User.objects.create(
                username=username,
                openid=openid,
                unionid=unionid,
                avatar=avatar or None
            )
            if nickname:
                user.profile.nickname = nickname
                user.profile.save()
            logger.info(f'微信用户注册成功: {username}')
        else:
            # Update user info if provided
            if avatar and not user.avatar:
                user.avatar = avatar
                user.save(update_fields=['avatar'])
            if nickname and not user.profile.nickname:
                user.profile.nickname = nickname
                user.profile.save(update_fields=['nickname'])

        if user.status == User.Status.INACTIVE:
            return ApiResponse.error(
                message='账号已被禁用',
                status_code=status.HTTP_403_FORBIDDEN
            )

        refresh = RefreshToken.for_user(user)
        
        # 记录登录 IP
        client_ip = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]
        user.last_login_ip = client_ip
        user.save(update_fields=['last_login_ip'])
        UserLoginLog.objects.create(
            user=user,
            ip_address=client_ip,
            user_agent=user_agent
        )
        
        logger.info(f'微信用户登录成功: {user.username}, IP: {client_ip}')

        return ApiResponse.success(
            data={
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'avatar': user.avatar,
                    'nickname': user.profile.nickname if hasattr(user, 'profile') else None,
                    'is_new': user.created_at == user.updated_at,
                }
            },
            message='登录成功'
        )
