# Create your models here.
from django.db import models
from django.contrib.auth.models import User
import os
import shutil
from django.conf import settings

class KnowledgePost(models.Model):
    CONTENT_TYPES = (
        ('VIDEO', 'Video'),
        ('IMAGE', 'Photo'),
        ('BLOG', 'Blog Article'),
    )

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, help_text="Blog content or video description.")
    content_type = models.CharField(max_length=10, choices=CONTENT_TYPES, default='BLOG')
    
    # Media Fields
    thumbnail = models.ImageField(upload_to='thumbnails/', blank=True, null=True)
    image_file = models.ImageField(upload_to='posts/images/', blank=True, null=True)
    video_file = models.FileField(upload_to='posts/videos/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name='liked_posts', blank=True)

    @property
    def total_likes(self):
        return self.likes.count()

    def save(self, *args, **kwargs):
        """Override save to ensure files are persisted to disk and media dirs exist"""
        # Ensure media subdirectories exist
        media_root = settings.MEDIA_ROOT
        for subdir in ['posts/videos', 'posts/images', 'thumbnails']:
            dir_path = os.path.join(media_root, subdir)
            os.makedirs(dir_path, exist_ok=True)
        
        print(f"\n[MODEL SAVE] Called for post: {self.title}")
        print(f"  Video file before save: {self.video_file}")
        print(f"  Image file before save: {self.image_file}")
        print(f"  Thumbnail before save: {self.thumbnail}")
        
        # Call parent save first
        super().save(*args, **kwargs)
        
        print(f"  Video file after super().save(): {self.video_file}")
        print(f"  Video file name: {self.video_file.name if self.video_file else 'None'}")
        
        # Verify files exist after save
        for field_name in ['video_file', 'image_file', 'thumbnail']:
            field = getattr(self, field_name)
            if field:
                try:
                    path = field.path
                    exists = os.path.exists(path)
                    print(f"  {field_name}: {path[:50]}... exists={exists}")
                    if exists:
                        size = os.path.getsize(path)
                        print(f"    Size: {size} bytes")
                except Exception as e:
                    print(f"  {field_name} error: {e}")

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']

class PostComment(models.Model):
    post = models.ForeignKey(KnowledgePost, related_name='comments', on_delete=models.CASCADE)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']