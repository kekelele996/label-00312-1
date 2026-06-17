"""
Browsing History admin
"""
from django.contrib import admin
from .models import BrowsingHistory


@admin.register(BrowsingHistory)
class BrowsingHistoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product', 'viewed_at']
    list_filter = ['viewed_at']
    search_fields = ['user__username', 'product__name', 'product__brand']
    ordering = ['-viewed_at']
    raw_id_fields = ['user', 'product']
    readonly_fields = ['viewed_at']
