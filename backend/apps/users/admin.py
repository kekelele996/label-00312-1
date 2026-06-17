"""
User admin
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile, UserLoginLog


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = '用户资料'


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['id', 'username', 'email', 'phone', 'last_login_ip', 'status', 'is_staff', 'created_at']
    list_filter = ['status', 'is_staff', 'is_active']
    search_fields = ['username', 'email', 'phone', 'last_login_ip']
    ordering = ['-created_at']
    inlines = [UserProfileInline]
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('个人信息', {'fields': ('email', 'phone', 'avatar')}),
        ('微信信息', {'fields': ('openid', 'unionid')}),
        ('登录信息', {'fields': ('last_login_ip',)}),
        ('权限', {'fields': ('is_active', 'is_staff', 'is_superuser', 'status', 'groups', 'user_permissions')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ['last_login_ip']


@admin.register(UserLoginLog)
class UserLoginLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'ip_address', 'user_agent_short', 'login_time']
    list_filter = ['login_time']
    search_fields = ['user__username', 'ip_address']
    ordering = ['-login_time']
    raw_id_fields = ['user']
    readonly_fields = ['user', 'ip_address', 'user_agent', 'login_time']
    
    def user_agent_short(self, obj):
        """截断显示 User-Agent"""
        if obj.user_agent:
            return obj.user_agent[:50] + '...' if len(obj.user_agent) > 50 else obj.user_agent
        return '-'
    user_agent_short.short_description = 'User-Agent'
