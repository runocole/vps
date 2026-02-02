from rest_framework import serializers
from django.contrib.auth.models import User
from .models import BlogPost, Category, Tag, Comment

# User Profile Serializer
class UserProfileSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 
                 'is_staff', 'is_superuser', 'avatar_url', 'full_name']
        read_only_fields = fields
    
    def get_avatar_url(self, obj):
        if hasattr(obj, 'profile') and obj.profile.profile_picture:
            return obj.profile.profile_picture.url
        name = obj.get_full_name() or obj.username
        return f"https://ui-avatars.com/api/?name={name}&background=random"
    
    def get_full_name(self, obj):
        return obj.get_full_name()

# Existing serializers below (update author fields)
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_staff']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description']

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug']

class CommentSerializer(serializers.ModelSerializer):
    author = UserProfileSerializer(read_only=True)  # Update this too
    
    class Meta:
        model = Comment
        fields = ['id', 'author', 'content', 'is_approved', 'created_at', 'updated_at']
        read_only_fields = ['author', 'created_at', 'updated_at']

class BlogPostListSerializer(serializers.ModelSerializer):
    author = UserProfileSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comment_count = serializers.SerializerMethodField()
    featured_image_url = serializers.SerializerMethodField()  # Add this
    
    class Meta:
        model = BlogPost
        fields = ['id', 'title', 'slug', 'author', 'excerpt', 
                 'featured_image', 'featured_image_url', 
                 'meta_description', 'seo_keywords',    
                 'category', 'tags', 'status', 'view_count', 'is_featured',
                 'published_date', 'created_at', 'comment_count']
    
    def get_comment_count(self, obj):
        return obj.comments.filter(is_approved=True).count()
    
    def get_featured_image_url(self, obj):
        """Get URL from Cloudinary field or URL field"""
        if obj.featured_image:
            return obj.featured_image.url
        return obj.featured_image_url
    
class BlogPostDetailSerializer(BlogPostListSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    
    class Meta(BlogPostListSerializer.Meta):
        fields = BlogPostListSerializer.Meta.fields + ['content', 'comments']

class BlogPostCreateSerializer(serializers.ModelSerializer):
    author = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = BlogPost
        fields = ['id', 'title', 'content', 'excerpt', 'meta_description', 'seo_keywords', 
                 'featured_image', 'featured_image_url', 'category', 'tags', 'status', 
                 'is_featured', 'scheduled_publish_date', 'author']  # Added featured_image_url
    
    def validate(self, data):
        # If both featured_image and featured_image_url provided, prioritize featured_image
        if data.get('featured_image') and data.get('featured_image_url'):
            data.pop('featured_image_url', None)  
        return data
    
    def create(self, validated_data):
        tags = validated_data.pop('tags', [])
        blog_post = BlogPost.objects.create(**validated_data)
        blog_post.tags.set(tags)
        return blog_post
    
    def update(self, instance, validated_data):
        tags = validated_data.pop('tags', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if tags is not None:
            instance.tags.set(tags)
        
        instance.save()
        return instance