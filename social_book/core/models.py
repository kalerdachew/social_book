
from unittest.util import _MAX_LENGTH
from xml.parsers.expat import model
from django.db import models  # type: ignore[reportMissingModuleSource]
from django.contrib.auth import get_user_model  # type: ignore[reportMissingModuleSource]
import uuid
from datetime import datetime

User=get_user_model()

class Profile(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    id_user=models.IntegerField()
    bio=models.TextField(blank=True)
    profileimg=models.ImageField(upload_to='profile_images',default='blank-profile-picture.jpg')
    location=models.CharField(max_length=100,blank=True)
    def __str__(self):
        return (self.user.username) # type: ignore

class Post(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts'
    )

    image = models.ImageField(
        upload_to='uploaded_images'
    )

    caption = models.TextField()

    created_at = models.DateTimeField(default=datetime.now)

    likes = models.ManyToManyField(
        User,
        related_name='post_likes',
        blank=True
    )

    dislikes = models.ManyToManyField(
        User,
        related_name='post_dislikes',
        blank=True
    )

    def __str__(self):
        return self.user.username

class LikePost(models.Model):
 post_id=models.CharField(max_length=500)
 username=models.CharField(max_length=500)

 def __str__(self):
     return self.username
 
class follow(models.Model):
  follower=models.ForeignKey(User,related_name='following',on_delete=models.CASCADE)
  followed=models.ForeignKey(User,related_name='followers',on_delete=models.CASCADE)
  created_at=models.DateTimeField(default=datetime.now)

  class Meta:
     unique_together=('follower','followed')

class Notification(models.Model):

    NOTIFICATION_TYPES = (
        ('follow', 'Follow'),
        ('like', 'Like'),
    )

    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications_received'
    )

    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications_sent'
    )

    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES
    )

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.sender.username} - {self.notification_type}"

#messageing model
class Message(models.Model):

    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )

    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_messages'
    )

    body = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender.username} → {self.receiver.username}"
      