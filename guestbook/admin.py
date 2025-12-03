from django.contrib import admin

from django.contrib import admin
from .models import Message, Comment

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('nickname', 'content', 'created_at', 'likes_count')
    list_filter = ('created_at',)
    search_fields = ('nickname', 'content')

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('nickname', 'content', 'message', 'created_at')
    list_filter = ('created_at',)

