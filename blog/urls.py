from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.decorators import permission_classes
from django.conf import settings
from django.conf.urls.static import static
import os
from datetime import datetime

from .views import BlogPostViewSet, CategoryViewSet, TagViewSet, CommentViewSet, UserViewSet

router = DefaultRouter()
router.register(r'posts', BlogPostViewSet, basename='post')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'tags', TagViewSet, basename='tag')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'users', UserViewSet, basename='user')

@api_view(['POST'])
@permission_classes([AllowAny])
def upload_image(request):
    """
    Handle file uploads for blog images
    """
    if 'file' not in request.FILES:
        return Response({'error': 'No file provided'}, status=400)
    
    uploaded_file = request.FILES['file']
    
    # Generate unique filename to avoid conflicts
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename, extension = os.path.splitext(uploaded_file.name)
    
    # Clean filename (remove special characters)
    clean_filename = ''.join(c for c in filename if c.isalnum() or c in (' ', '-', '_')).rstrip()
    clean_filename = clean_filename.replace(' ', '_')
    
    unique_filename = f"{clean_filename}_{timestamp}{extension}"
    
    # Create uploads directory if it doesn't exist
    uploads_dir = os.path.join(settings.MEDIA_ROOT, 'blog_uploads')
    os.makedirs(uploads_dir, exist_ok=True)
    
    # Save the file
    file_path = os.path.join(uploads_dir, unique_filename)
    
    with open(file_path, 'wb+') as destination:
        for chunk in uploaded_file.chunks():
            destination.write(chunk)
    
    # Return the URL for the uploaded file
    file_url = f"{settings.MEDIA_URL}blog_uploads/{unique_filename}"
    return Response({
        'url': file_url,
        'filename': unique_filename,
        'message': 'File uploaded successfully'
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user(request):
    user = request.user
    return Response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'is_staff': user.is_staff,
        'is_superuser': user.is_superuser,
    })

urlpatterns = [
    path('', include(router.urls)),
    path('auth/user/', current_user, name='current-user'),
    path('upload/', upload_image, name='upload-image'),
    path('auth/', include('rest_framework.urls')),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)