"""
Browsing History models
"""
from django.db import models
from django.conf import settings
from django.utils import timezone
from apps.products.models import WiFiProduct


class BrowsingHistory(models.Model):
    """
    User browsing history model
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='browsing_history',
        verbose_name='用户'
    )
    product = models.ForeignKey(
        WiFiProduct,
        on_delete=models.CASCADE,
        related_name='browsing_history',
        verbose_name='产品'
    )
    viewed_at = models.DateTimeField('浏览时间', auto_now_add=True)

    class Meta:
        db_table = 'browsing_history'
        verbose_name = '浏览足迹'
        verbose_name_plural = verbose_name
        ordering = ['-viewed_at']
        unique_together = ['user', 'product']

    def __str__(self):
        return f'{self.user.username} 浏览 {self.product.name}'

    @classmethod
    def record_view(cls, user, product):
        """
        Record a product view. If the user has already viewed this product,
        update the viewed_at timestamp instead of creating a new record.
        """
        history, created = cls.objects.get_or_create(
            user=user,
            product=product,
            defaults={'viewed_at': timezone.now()}
        )
        if not created:
            history.viewed_at = timezone.now()
            history.save(update_fields=['viewed_at'])
        return history
