"""
Browse history admin
"""
from django.contrib import admin
from .models import BrowseHistory


@admin.register(BrowseHistory)
class BrowseHistoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['user__username', 'product__name']
    ordering = ['-updated_at']
    raw_id_fields = ['user', 'product']
    readonly_fields = ['created_at', 'updated_at']
