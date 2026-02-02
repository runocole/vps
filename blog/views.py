from django.contrib.auth.models import User
from django_filters import rest_framework as filters
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import filters as drf_filters

from .models import BlogPost, Category, Tag, Comment
from .serializers import (
    BlogPostListSerializer, BlogPostDetailSerializer, 
    BlogPostCreateSerializer, CategorySerializer,
    TagSerializer, CommentSerializer, UserSerializer
)

class IsStaffOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff

class BlogPostViewSet(viewsets.ModelViewSet):
    queryset = BlogPost.objects.all()
    lookup_field = 'slug'
    
    def get_permissions(self):
        # Allow anyone to view posts (GET, HEAD, OPTIONS)
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.AllowAny()]
        # Require authentication for write operations
        return [permissions.IsAuthenticated(), IsStaffOrReadOnly()]
    filter_backends = [filters.DjangoFilterBackend, drf_filters.SearchFilter, drf_filters.OrderingFilter]
    filterset_fields = ['category', 'status', 'author', 'is_featured']
    search_fields = ['title', 'content', 'excerpt']
    ordering_fields = ['published_date', 'created_at', 'view_count']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return BlogPostListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return BlogPostCreateSerializer
        return BlogPostDetailSerializer
    
    def get_queryset(self):
        queryset = BlogPost.objects.all()
        
        # For non-staff users, only show published posts
        if not self.request.user.is_staff:
            queryset = queryset.filter(status='published')
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def publish(self, request, pk=None):
        blog_post = self.get_object()
        if request.user.is_staff:
            blog_post.status = 'published'
            blog_post.save()
            return Response({'status': 'published'})
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsStaffOrReadOnly]
    lookup_field = 'slug'

class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsStaffOrReadOnly]
    lookup_field = 'slug'

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        queryset = Comment.objects.all()
        post_id = self.request.query_params.get('post', None)
        if post_id:
            queryset = queryset.filter(post_id=post_id)
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]