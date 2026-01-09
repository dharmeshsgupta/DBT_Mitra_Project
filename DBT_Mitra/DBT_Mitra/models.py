from django.contrib.auth.models import User
from django.db import models
from django.conf import settings

# Avoid running database queries at import time. Printing or querying
# superusers during module import can cause Django system checks and
# management commands to access the database too early and raise warnings.
class Question(models.Model):
    # Links question to the specific user account
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    # Stores who liked the question
    likes = models.ManyToManyField(User, related_name='faq_likes', blank=True)

    @property
    def total_likes(self):
        return self.likes.count()

    class Meta:
        # Default ordering: Most liked first, then newest
        ordering = ['-created_at']

class Reply(models.Model):
    # Links reply to the question and the user account who wrote it
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='replies')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Default ordering: Newest first
        ordering = ['-created_at']
        
        


class ChatMessage(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('model', 'Model'),
    ]
    
    # Link the message to the specific logged-in user
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_history')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Indexing the composite query (searching by user AND sorting by time)
        indexes = [
            models.Index(fields=['user', '-timestamp']),
        ]
        ordering = ['timestamp']
        verbose_name = 'Chat Message'
        verbose_name_plural = 'Chat Messages'

    def __str__(self):
        return f"{self.user.username} ({self.role}): {self.text[:30]}..."
