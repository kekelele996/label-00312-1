"""
Browse history serializers
"""
from rest_framework import serializers
from .models import BrowseHistory
from apps.products.serializers import WiFiProductListSerializer


class BrowseHistorySerializer(serializers.ModelSerializer):
    """
    Browse history serializer
    """
    product = WiFiProductListSerializer(read_only=True)

    class Meta:
        model = BrowseHistory
        fields = ['id', 'product', 'created_at', 'updated_at']


class BrowseHistoryAdminSerializer(serializers.ModelSerializer):
    """
    Browse history admin serializer
    """
    username = serializers.CharField(source='user.username', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = BrowseHistory
        fields = ['id', 'username', 'product_name', 'created_at', 'updated_at']
