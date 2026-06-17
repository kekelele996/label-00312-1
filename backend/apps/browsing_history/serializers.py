"""
Browsing History serializers
"""
from rest_framework import serializers
from .models import BrowsingHistory
from apps.products.serializers import WiFiProductListSerializer


class BrowsingHistorySerializer(serializers.ModelSerializer):
    """
    Browsing history serializer
    """
    product = WiFiProductListSerializer(read_only=True)

    class Meta:
        model = BrowsingHistory
        fields = ['id', 'product', 'viewed_at']


class BrowsingHistoryCreateSerializer(serializers.Serializer):
    """
    Browsing history create serializer
    """
    product_id = serializers.IntegerField(required=True)

    def validate_product_id(self, value):
        from apps.products.models import WiFiProduct
        if not WiFiProduct.objects.filter(pk=value).exists():
            raise serializers.ValidationError('产品不存在')
        return value
