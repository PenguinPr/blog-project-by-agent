from django.db import models

class ChatMessage(models.Model):
    room_name = models.CharField(max_length=255, verbose_name='房间名')
    nickname = models.CharField(max_length=50, verbose_name='昵称')
    content = models.TextField(blank=True, verbose_name='内容')
    image = models.ImageField(upload_to='chat_images/', blank=True, null=True, verbose_name='图片')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        ordering = ['created_at']
        verbose_name = '聊天消息'
        verbose_name_plural = '聊天消息'
        
    def __str__(self):
        return f"[{self.room_name}] {self.nickname}: {self.content[:20]}"
