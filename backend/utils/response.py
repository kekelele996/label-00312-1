"""
Unified API response
"""
from rest_framework.response import Response
from rest_framework import status


class ApiResponse:
    """
    Unified API response class
    """
    @staticmethod
    def success(data=None, message='success', status_code=status.HTTP_200_OK):
        """
        Success response
        """
        response_data = {
            'code': 0,
            'message': message,
            'data': data
        }
        return Response(response_data, status=status_code)

    @staticmethod
    def error(message='error', errors=None, status_code=status.HTTP_400_BAD_REQUEST, code=-1):
        """
        Error response
        """
        response_data = {
            'code': code,
            'message': message,
            'errors': errors
        }
        return Response(response_data, status=status_code)

    @staticmethod
    def paginated(data, total, page, page_size, message='success'):
        """
        Paginated response
        """
        response_data = {
            'code': 0,
            'message': message,
            'data': {
                'list': data,
                'pagination': {
                    'total': total,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': (total + page_size - 1) // page_size
                }
            }
        }
        return Response(response_data)
