"""
Browse history admin
"""
from django.contrib import admin
from .models import BrowseHistory


@admin.register(BrowseHistory)
class BrowseHistoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product', 'viewed_at']
    list_filter = ['viewed_at']
    search_fields = ['user__username', 'product__name']
    ordering = ['-viewed_at']
    raw_id_fields = ['user', 'product']
    readonly_fields = ['viewed_at']
