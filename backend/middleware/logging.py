"""
Request logging middleware
"""
import time
import logging
import json

logger = logging.getLogger('apps')


class RequestLoggingMiddleware:
    """
    Middleware to log all requests
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Start time
        start_time = time.time()

        # Get request info
        request_info = {
            'method': request.method,
            'path': request.path,
            'user': str(request.user) if hasattr(request, 'user') else 'Anonymous',
            'ip': self.get_client_ip(request),
        }

        # Process request
        response = self.get_response(request)

        # Calculate duration
        duration = time.time() - start_time

        # Log request
        log_message = (
            f"{request_info['method']} {request_info['path']} "
            f"- {response.status_code} - {duration:.3f}s "
            f"- User: {request_info['user']} - IP: {request_info['ip']}"
        )

        if response.status_code >= 400:
            logger.warning(log_message)
        else:
            logger.info(log_message)

        return response

    def get_client_ip(self, request):
        """
        Get client IP address
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '')
        return ip
