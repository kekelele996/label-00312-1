"""
Browse history models
"""
from django.db import models
from django.conf import settings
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
    created_at = models.DateTimeField('首次浏览时间', auto_now_add=True)
    updated_at = models.DateTimeField('最近浏览时间', auto_now=True)

    class Meta:
        db_table = 'browse_history'
        verbose_name = '浏览足迹'
        verbose_name_plural = verbose_name
        ordering = ['-updated_at']
        unique_together = ['user', 'product']

    def __str__(self):
        return f'{self.user.username} 浏览 {self.product.name}'
