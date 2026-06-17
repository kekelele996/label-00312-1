"""
Custom exception handling
"""
import logging
from rest_framework.views import exception_handler
from rest_framework import status
from rest_framework.exceptions import (
    AuthenticationFailed,
    NotAuthenticated,
    PermissionDenied,
    NotFound,
    ValidationError
)
from django.http import Http404
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied

logger = logging.getLogger('apps')


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        # Customize response format
        custom_response_data = {
            'code': -1,
            'message': 'error',
            'errors': None
        }

        if isinstance(exc, (AuthenticationFailed, NotAuthenticated)):
            custom_response_data['code'] = 401
            custom_response_data['message'] = '认证失败，请重新登录'
            response.status_code = status.HTTP_401_UNAUTHORIZED
        
        elif isinstance(exc, PermissionDenied):
            custom_response_data['code'] = 403
            custom_response_data['message'] = '权限不足'
            response.status_code = status.HTTP_403_FORBIDDEN
        
        elif isinstance(exc, NotFound) or isinstance(exc, Http404):
            custom_response_data['code'] = 404
            custom_response_data['message'] = '资源不存在'
            response.status_code = status.HTTP_404_NOT_FOUND
        
        elif isinstance(exc, ValidationError):
            custom_response_data['code'] = 400
            custom_response_data['message'] = '参数验证失败'
            custom_response_data['errors'] = exc.detail
            response.status_code = status.HTTP_400_BAD_REQUEST
        
        else:
            custom_response_data['message'] = str(exc.detail) if hasattr(exc, 'detail') else str(exc)
            if hasattr(exc, 'detail'):
                custom_response_data['errors'] = exc.detail

        response.data = custom_response_data
        
        # Log error
        logger.error(f'API Error: {custom_response_data["message"]}', exc_info=True)

    else:
        # Handle unexpected exceptions
        logger.exception(f'Unexpected error: {str(exc)}')
        from rest_framework.response import Response
        return Response(
            {
                'code': 500,
                'message': '服务器内部错误',
                'errors': str(exc) if logger.level <= logging.DEBUG else None
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    return response


class BusinessException(Exception):
    """
    Custom business exception
    """
    def __init__(self, message, code=-1, status_code=status.HTTP_400_BAD_REQUEST):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)
