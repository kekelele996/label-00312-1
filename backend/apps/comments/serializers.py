"""
Comment serializers
"""
from rest_framework import serializers
from .models import Comment, CommentLike


class CommentUserSerializer(serializers.Serializer):
    """
    Comment user info serializer
    """
    id = serializers.IntegerField()
    username = serializers.CharField()
    avatar = serializers.CharField()
    nickname = serializers.SerializerMethodField()

    def get_nickname(self, obj):
        if hasattr(obj, 'profile') and obj.profile:
            return obj.profile.nickname
        return obj.username


class CommentSerializer(serializers.ModelSerializer):
    """
    Comment serializer
    """
    user = CommentUserSerializer(read_only=True)
    images = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    replies_count = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            'id', 'user', 'content', 'rating', 'images',
            'like_count', 'is_liked', 'replies_count',
            'status', 'created_at'
        ]

    def get_images(self, obj):
        return obj.get_images_list()

    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return CommentLike.objects.filter(user=request.user, comment=obj).exists()
        return False

    def get_replies_count(self, obj):
        return obj.replies.filter(status=Comment.Status.APPROVED).count()


class CommentDetailSerializer(CommentSerializer):
    """
    Comment detail serializer with replies
    """
    replies = serializers.SerializerMethodField()

    class Meta(CommentSerializer.Meta):
        fields = CommentSerializer.Meta.fields + ['replies']

    def get_replies(self, obj):
        replies = obj.replies.filter(status=Comment.Status.APPROVED)[:5]
        return CommentSerializer(replies, many=True, context=self.context).data


class CommentCreateSerializer(serializers.ModelSerializer):
    """
    Comment create serializer
    """
    images = serializers.ListField(child=serializers.CharField(), required=False)

    class Meta:
        model = Comment
        fields = ['product', 'parent', 'content', 'rating', 'images']

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError('评分必须在1-5之间')
        return value

    def validate_content(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError('评论内容至少5个字符')
        if len(value) > 1000:
            raise serializers.ValidationError('评论内容不能超过1000个字符')
        return value.strip()

    def create(self, validated_data):
        images = validated_data.pop('images', [])
        comment = Comment.objects.create(**validated_data)
        if images:
            comment.set_images_list(images)
            comment.save()
        return comment


class CommentUpdateSerializer(serializers.ModelSerializer):
    """
    Comment update serializer
    """
    images = serializers.ListField(child=serializers.CharField(), required=False)

    class Meta:
        model = Comment
        fields = ['content', 'rating', 'images']

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError('评分必须在1-5之间')
        return value

    def update(self, instance, validated_data):
        images = validated_data.pop('images', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if images is not None:
            instance.set_images_list(images)
        
        instance.save()
        return instance


class ProductCommentSerializer(serializers.ModelSerializer):
    """
    Product comment list serializer (for product detail page)
    """
    user = CommentUserSerializer(read_only=True)
    images = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            'id', 'user', 'content', 'rating', 'images',
            'like_count', 'is_liked', 'created_at'
        ]

    def get_images(self, obj):
        return obj.get_images_list()

    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return CommentLike.objects.filter(user=request.user, comment=obj).exists()
        return False
