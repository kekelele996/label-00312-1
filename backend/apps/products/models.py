"""
WiFi Product models
"""
import json
from django.db import models
from apps.common.models import SoftDeleteModel


class WiFiProduct(SoftDeleteModel):
    """
    WiFi Product model
    """
    class Status(models.IntegerChoices):
        OFFLINE = 0, '下架'
        ONLINE = 1, '上架'

    class WiFiStandard(models.TextChoices):
        WIFI4 = 'wifi4', 'Wi-Fi 4 (802.11n)'
        WIFI5 = 'wifi5', 'Wi-Fi 5 (802.11ac)'
        WIFI6 = 'wifi6', 'Wi-Fi 6 (802.11ax)'
        WIFI6E = 'wifi6e', 'Wi-Fi 6E'
        WIFI7 = 'wifi7', 'Wi-Fi 7 (802.11be)'

    class FrequencyBand(models.TextChoices):
        SINGLE_24G = '2.4g', '2.4GHz'
        SINGLE_5G = '5g', '5GHz'
        DUAL = 'dual', '双频 (2.4GHz + 5GHz)'
        TRI = 'tri', '三频'

    name = models.CharField('产品名称', max_length=200)
    brand = models.CharField('品牌', max_length=100)
    model = models.CharField('型号', max_length=100)
    price = models.DecimalField('价格', max_digits=10, decimal_places=2)
    description = models.TextField('产品描述', blank=True, null=True)
    cover_image = models.CharField('封面图', max_length=500, blank=True, null=True)
    images = models.TextField('产品图片', blank=True, null=True, help_text='JSON数组格式')
    
    # WiFi specifications
    wifi_standard = models.CharField(
        'WiFi标准', 
        max_length=20, 
        choices=WiFiStandard.choices,
        default=WiFiStandard.WIFI6
    )
    frequency_band = models.CharField(
        '频段', 
        max_length=20, 
        choices=FrequencyBand.choices,
        default=FrequencyBand.DUAL
    )
    max_speed = models.IntegerField('最大速率(Mbps)', default=0)
    coverage_area = models.IntegerField('覆盖面积(㎡)', default=0)
    max_devices = models.IntegerField('最大连接设备数', default=0)
    has_mesh = models.BooleanField('支持Mesh组网', default=False)
    has_wifi6 = models.BooleanField('支持WiFi6', default=False)
    features = models.TextField('特性标签', blank=True, null=True, help_text='JSON数组格式')
    
    # Statistics
    rating = models.DecimalField('评分', max_digits=2, decimal_places=1, default=0)
    review_count = models.IntegerField('评论数', default=0)
    favorite_count = models.IntegerField('收藏数', default=0)
    
    status = models.SmallIntegerField('状态', choices=Status.choices, default=Status.ONLINE)
    sort_order = models.IntegerField('排序', default=0)

    class Meta:
        db_table = 'wifi_product'
        verbose_name = 'WiFi产品'
        verbose_name_plural = verbose_name
        ordering = ['-sort_order', '-created_at']

    def __str__(self):
        return f'{self.brand} {self.name}'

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

    def get_features_list(self):
        """Get features as list"""
        if self.features:
            try:
                return json.loads(self.features)
            except json.JSONDecodeError:
                return []
        return []

    def set_features_list(self, features_list):
        """Set features from list"""
        self.features = json.dumps(features_list)

    def update_statistics(self):
        """Update rating and review count from comments"""
        from apps.comments.models import Comment
        comments = Comment.objects.filter(product=self, status=Comment.Status.APPROVED)
        count = comments.count()
        if count > 0:
            avg_rating = comments.aggregate(models.Avg('rating'))['rating__avg']
            self.rating = round(avg_rating, 1) if avg_rating else 0
        else:
            self.rating = 0
        self.review_count = count
        self.save(update_fields=['rating', 'review_count'])
