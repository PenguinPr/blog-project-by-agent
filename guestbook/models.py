from django.db import models

class Message(models.Model):
    nickname = models.CharField(max_length=50, verbose_name="昵称")
    content = models.TextField(verbose_name="留言内容")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="留言时间")
    likes_count = models.PositiveIntegerField(default=0, verbose_name="点赞数")

    class Meta:
        ordering = ['-created_at']
        verbose_name = "留言"
        verbose_name_plural = "留言"

    def __str__(self):
        return f"{self.nickname}: {self.content[:20]}"

class Comment(models.Model):
    message = models.ForeignKey(Message, related_name="comments", on_delete=models.CASCADE, verbose_name="所属留言")
    nickname = models.CharField(max_length=50, verbose_name="回复者昵称")
    content = models.TextField(verbose_name="回复内容")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="回复时间")

    class Meta:
        ordering = ['created_at']
        verbose_name = "回复"
        verbose_name_plural = "回复"

    def __str__(self):
        return f"回复: {self.message}"


