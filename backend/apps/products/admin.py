"""
Product admin
"""
from django.contrib import admin
from .models import WiFiProduct


@admin.register(WiFiProduct)
class WiFiProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'brand', 'model', 'price', 'wifi_standard', 
                    'rating', 'review_count', 'status', 'sort_order', 'created_at']
    list_filter = ['status', 'brand', 'wifi_standard', 'frequency_band', 'has_mesh', 'has_wifi6']
    search_fields = ['name', 'brand', 'model', 'description']
    ordering = ['-created_at']
    list_editable = ['status', 'sort_order']
    
    fieldsets = (
        ('基本信息', {'fields': ('name', 'brand', 'model', 'price', 'description')}),
        ('图片', {'fields': ('cover_image', 'images')}),
        ('WiFi规格', {'fields': ('wifi_standard', 'frequency_band', 'max_speed', 
                                'coverage_area', 'max_devices', 'has_mesh', 'has_wifi6')}),
        ('特性', {'fields': ('features',)}),
        ('统计', {'fields': ('rating', 'review_count', 'favorite_count'), 'classes': ('collapse',)}),
        ('状态', {'fields': ('status', 'sort_order')}),
    )
