"""
Product serializers
"""
from rest_framework import serializers
from .models import WiFiProduct


class WiFiProductListSerializer(serializers.ModelSerializer):
    """
    WiFi product list serializer
    """
    wifi_standard_display = serializers.CharField(source='get_wifi_standard_display', read_only=True)
    frequency_band_display = serializers.CharField(source='get_frequency_band_display', read_only=True)
    features = serializers.SerializerMethodField()

    class Meta:
        model = WiFiProduct
        fields = [
            'id', 'name', 'brand', 'model', 'price', 'cover_image',
            'wifi_standard', 'wifi_standard_display',
            'frequency_band', 'frequency_band_display',
            'max_speed', 'has_mesh', 'has_wifi6',
            'rating', 'review_count', 'favorite_count',
            'features', 'status'
        ]

    def get_features(self, obj):
        return obj.get_features_list()


class WiFiProductDetailSerializer(serializers.ModelSerializer):
    """
    WiFi product detail serializer
    """
    wifi_standard_display = serializers.CharField(source='get_wifi_standard_display', read_only=True)
    frequency_band_display = serializers.CharField(source='get_frequency_band_display', read_only=True)
    images = serializers.SerializerMethodField()
    features = serializers.SerializerMethodField()
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = WiFiProduct
        fields = [
            'id', 'name', 'brand', 'model', 'price', 'description',
            'cover_image', 'images',
            'wifi_standard', 'wifi_standard_display',
            'frequency_band', 'frequency_band_display',
            'max_speed', 'coverage_area', 'max_devices',
            'has_mesh', 'has_wifi6', 'features',
            'rating', 'review_count', 'favorite_count',
            'is_favorited', 'status', 'created_at'
        ]

    def get_images(self, obj):
        return obj.get_images_list()

    def get_features(self, obj):
        return obj.get_features_list()

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            from apps.favorites.models import Favorite
            return Favorite.objects.filter(user=request.user, product=obj).exists()
        return False


class WiFiProductCreateSerializer(serializers.ModelSerializer):
    """
    WiFi product create/update serializer (admin)
    """
    images = serializers.ListField(child=serializers.CharField(), required=False)
    features = serializers.ListField(child=serializers.CharField(), required=False)

    class Meta:
        model = WiFiProduct
        fields = [
            'name', 'brand', 'model', 'price', 'description',
            'cover_image', 'images',
            'wifi_standard', 'frequency_band',
            'max_speed', 'coverage_area', 'max_devices',
            'has_mesh', 'has_wifi6', 'features',
            'status', 'sort_order'
        ]

    def create(self, validated_data):
        images = validated_data.pop('images', [])
        features = validated_data.pop('features', [])
        product = WiFiProduct.objects.create(**validated_data)
        product.set_images_list(images)
        product.set_features_list(features)
        product.save()
        return product

    def update(self, instance, validated_data):
        images = validated_data.pop('images', None)
        features = validated_data.pop('features', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if images is not None:
            instance.set_images_list(images)
        if features is not None:
            instance.set_features_list(features)
        
        instance.save()
        return instance
