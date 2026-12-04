from django.contrib import admin
from .import models

admin.site.register(models.Profile)
admin.site.register(models.Post)
admin.site.register(models.LikePost)
admin.site.register(models.follow)
admin.site.register(models.Notification)
# Register your models here.
