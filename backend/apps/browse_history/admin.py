"""
Browse History admin
"""
from django.contrib import admin
from .models import BrowseHistory


@admin.register(BrowseHistory)
class BrowseHistoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product', 'ip_address', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'product__name', 'ip_address']
    ordering = ['-created_at']
    raw_id_fields = ['user', 'product']
    date_hierarchy = 'created_at'
