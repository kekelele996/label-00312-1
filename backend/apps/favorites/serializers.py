"""
Favorite serializers
"""
from rest_framework import serializers
from .models import Favorite
from apps.products.serializers import WiFiProductListSerializer


class FavoriteSerializer(serializers.ModelSerializer):
    """
    Favorite serializer
    """
    product = WiFiProductListSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'product', 'created_at']


class FavoriteCreateSerializer(serializers.Serializer):
    """
    Favorite create serializer
    """
    product_id = serializers.IntegerField(required=True)

    def validate_product_id(self, value):
        from apps.products.models import WiFiProduct
        if not WiFiProduct.objects.filter(pk=value).exists():
            raise serializers.ValidationError('产品不存在')
        return value
