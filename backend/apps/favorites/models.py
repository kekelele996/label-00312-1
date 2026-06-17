"""
Favorite models
"""
from django.db import models
from django.conf import settings
from apps.products.models import WiFiProduct


class Favorite(models.Model):
    """
    User favorite model
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name='用户'
    )
    product = models.ForeignKey(
        WiFiProduct,
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name='产品'
    )
    created_at = models.DateTimeField('收藏时间', auto_now_add=True)

    class Meta:
        db_table = 'favorite'
        verbose_name = '收藏'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']
        unique_together = ['user', 'product']

    def __str__(self):
        return f'{self.user.username} 收藏 {self.product.name}'

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            # Update product favorite count
            self.product.favorite_count = Favorite.objects.filter(product=self.product).count()
            self.product.save(update_fields=['favorite_count'])

    def delete(self, *args, **kwargs):
        product = self.product
        super().delete(*args, **kwargs)
        # Update product favorite count
        product.favorite_count = Favorite.objects.filter(product=product).count()
        product.save(update_fields=['favorite_count'])
