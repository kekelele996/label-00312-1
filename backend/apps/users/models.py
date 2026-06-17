"""
User models
"""
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from apps.common.models import BaseModel


class UserManager(BaseUserManager):
    """
    Custom user manager
    """
    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('用户名不能为空')
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('超级用户必须设置 is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('超级用户必须设置 is_superuser=True')
        
        return self.create_user(username, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin, BaseModel):
    """
    Custom user model
    """
    class Status(models.IntegerChoices):
        INACTIVE = 0, '禁用'
        ACTIVE = 1, '正常'

    username = models.CharField('用户名', max_length=50, unique=True)
    email = models.EmailField('邮箱', max_length=100, blank=True, null=True)
    phone = models.CharField('手机号', max_length=20, blank=True, null=True)
    avatar = models.CharField('头像', max_length=500, blank=True, null=True)
    status = models.SmallIntegerField('状态', choices=Status.choices, default=Status.ACTIVE)
    
    # WeChat fields
    openid = models.CharField('微信OpenID', max_length=100, blank=True, null=True, unique=True)
    unionid = models.CharField('微信UnionID', max_length=100, blank=True, null=True)
    
    # IP 地址记录
    last_login_ip = models.GenericIPAddressField('最后登录IP', blank=True, null=True)
    
    is_staff = models.BooleanField('是否管理员', default=False)
    is_active = models.BooleanField('是否激活', default=True)

    objects = UserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.username
    
    def update_login_ip(self, ip_address):
        """更新最后登录 IP 并记录登录日志"""
        self.last_login_ip = ip_address
        self.save(update_fields=['last_login_ip'])
        UserLoginLog.objects.create(user=self, ip_address=ip_address)


class UserProfile(BaseModel):
    """
    User profile model
    """
    class Gender(models.IntegerChoices):
        UNKNOWN = 0, '未知'
        MALE = 1, '男'
        FEMALE = 2, '女'

    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='profile',
        verbose_name='用户'
    )
    nickname = models.CharField('昵称', max_length=50, blank=True, null=True)
    gender = models.SmallIntegerField('性别', choices=Gender.choices, default=Gender.UNKNOWN)
    birthday = models.DateField('生日', blank=True, null=True)
    address = models.CharField('地址', max_length=200, blank=True, null=True)
    bio = models.TextField('个人简介', blank=True, null=True)

    class Meta:
        db_table = 'user_profile'
        verbose_name = '用户资料'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f'{self.user.username}的资料'


class UserLoginLog(models.Model):
    """
    用户登录日志模型，记录每次登录的 IP 地址
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='login_logs',
        verbose_name='用户'
    )
    ip_address = models.GenericIPAddressField('登录IP', blank=True, null=True)
    user_agent = models.CharField('User-Agent', max_length=500, blank=True, null=True)
    login_time = models.DateTimeField('登录时间', auto_now_add=True)

    class Meta:
        db_table = 'user_login_log'
        verbose_name = '登录日志'
        verbose_name_plural = verbose_name
        ordering = ['-login_time']

    def __str__(self):
        return f'{self.user.username} - {self.ip_address} - {self.login_time}'
