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
        related_name='browse_history',
        verbose_name='用户'
    )
    product = models.ForeignKey(
        WiFiProduct,
        on_delete=models.CASCADE,
        related_name='browse_history',
        verbose_name='产品'
    )
    viewed_at = models.DateTimeField('浏览时间', auto_now_add=True)

    class Meta:
        db_table = 'browse_history'
        verbose_name = '浏览历史'
        verbose_name_plural = verbose_name
        ordering = ['-viewed_at']
        unique_together = ['user', 'product']

    def __str__(self):
        return f'{self.user.username} 浏览 {self.product.name}'

    @classmethod
    def record(cls, user, product):
        """
        Record a browse history entry.
        If the user has browsed this product before, update the viewed_at timestamp.
        This ensures each product only has one record per user (the most recent one).
        """
        from django.utils import timezone
        history, created = cls.objects.update_or_create(
            user=user,
            product=product,
            defaults={'viewed_at': timezone.now()}
        )
        return history
