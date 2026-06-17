"""
Comment models
"""
import json
from django.db import models
from django.conf import settings
from apps.common.models import SoftDeleteModel
from apps.products.models import WiFiProduct


class Comment(SoftDeleteModel):
    """
    Product comment model
    """
    class Status(models.IntegerChoices):
        PENDING = 0, '待审核'
        APPROVED = 1, '已通过'
        REJECTED = 2, '已拒绝'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='用户'
    )
    product = models.ForeignKey(
        WiFiProduct,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='产品'
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name='父评论'
    )
    content = models.TextField('评论内容')
    rating = models.SmallIntegerField('评分', default=5, help_text='1-5分')
    images = models.TextField('评论图片', blank=True, null=True, help_text='JSON数组格式')
    like_count = models.IntegerField('点赞数', default=0)
    status = models.SmallIntegerField('状态', choices=Status.choices, default=Status.APPROVED)
    ip_address = models.GenericIPAddressField('评论IP', blank=True, null=True, help_text='用户发表评论时的IP地址')

    class Meta:
        db_table = 'comment'
        verbose_name = '评论'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} 评论 {self.product.name}'

    def get_images_list(self):
        """Get images as list"""
        if self.images:
            try:
                return json.loads(self.images)
            except json.JSONDecodeError:
                return []
        return []

    def set_images_list(self, images_list):
        """Set images from list"""
        self.images = json.dumps(images_list)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update product statistics
        self.product.update_statistics()


class CommentLike(models.Model):
    """
    Comment like model
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comment_likes',
        verbose_name='用户'
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name='评论'
    )
    created_at = models.DateTimeField('点赞时间', auto_now_add=True)

    class Meta:
        db_table = 'comment_like'
        verbose_name = '评论点赞'
        verbose_name_plural = verbose_name
        unique_together = ['user', 'comment']

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            self.comment.like_count = CommentLike.objects.filter(comment=self.comment).count()
            self.comment.save(update_fields=['like_count'])

    def delete(self, *args, **kwargs):
        comment = self.comment
        super().delete(*args, **kwargs)
        comment.like_count = CommentLike.objects.filter(comment=comment).count()
        comment.save(update_fields=['like_count'])
