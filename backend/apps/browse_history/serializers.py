"""
Browse History serializers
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
        fields = ['id', 'product', 'created_at']
