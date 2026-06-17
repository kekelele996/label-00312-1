"""
Comment admin
"""
from django.contrib import admin
from .models import Comment, CommentLike


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product', 'rating', 'like_count', 'ip_address', 'status', 'created_at']
    list_filter = ['status', 'rating', 'created_at']
    search_fields = ['user__username', 'product__name', 'content', 'ip_address']
    ordering = ['-created_at']
    list_editable = ['status']
    raw_id_fields = ['user', 'product', 'parent']
    readonly_fields = ['ip_address']
    
    fieldsets = (
        ('基本信息', {'fields': ('user', 'product', 'parent')}),
        ('评论内容', {'fields': ('content', 'rating', 'images')}),
        ('统计', {'fields': ('like_count',)}),
        ('网络信息', {'fields': ('ip_address',)}),
        ('状态', {'fields': ('status',)}),
    )


@admin.register(CommentLike)
class CommentLikeAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'comment', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username']
    ordering = ['-created_at']
    raw_id_fields = ['user', 'comment']
