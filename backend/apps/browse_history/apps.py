"""
Browse history app config
"""
from django.apps import AppConfig


class BrowseHistoryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.browse_history'
    verbose_name = '浏览历史'
