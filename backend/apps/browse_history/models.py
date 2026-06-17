"""
Browse History models
"""
from django.db import models
from django.conf import settings
from django.utils import timezone
from apps.products.models import WiFiProduct


class BrowseHistory(models.Model):
    """
    User browse history model
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='browse_histories',
        verbose_name='用户'
    )
    product = models.ForeignKey(
        WiFiProduct,
        on_delete=models.CASCADE,
        related_name='browse_histories',
        verbose_name='产品'
    )
    ip_address = models.GenericIPAddressField('浏览IP', blank=True, null=True)
    created_at = models.DateTimeField('浏览时间')

    class Meta:
        db_table = 'browse_history'
        verbose_name = '浏览历史'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        unique_together = ['user', 'product']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['product']),
        ]

    def __str__(self):
        return f'{self.user.username} 浏览 {self.product.name}'

    @classmethod
    def add_history(cls, user, product, ip_address=None):
        """
        Add or update browse history record
        If user has browsed this product before, update the browse time
        """
        history, created = cls.objects.update_or_create(
            user=user,
            product=product,
            defaults={
                'created_at': timezone.now(),
                'ip_address': ip_address
            }
        )
        return history

    @classmethod
    def get_user_history(cls, user):
        """
        Get user browse history ordered by latest browse time desc
        Each product appears only once
        """
        return cls.objects.filter(user=user).select_related('product').order_by('-created_at')
