from django.contrib import admin
from .models import ChatMessage

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('room_name', 'nickname', 'short_content', 'created_at', 'has_image')
    list_filter = ('room_name', 'created_at')
    search_fields = ('content', 'nickname', 'room_name')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    actions = ['delete_all_messages_in_room']

    def short_content(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    short_content.short_description = '内容摘要'

    def has_image(self, obj):
        return bool(obj.image)
    has_image.boolean = True
    has_image.short_description = '包含图片'

    def delete_all_messages_in_room(self, request, queryset):
        """
        Custom action to delete ALL messages in the rooms of the selected messages.
        """
        # Get unique room names from the selected messages
        rooms = queryset.values_list('room_name', flat=True).distinct()
        
        if not rooms:
            return

        # Find all messages in these rooms
        messages_to_delete = ChatMessage.objects.filter(room_name__in=rooms)
        count = messages_to_delete.count()
        
        # Delete images first (optional, but good practice if signals aren't set up)
        for msg in messages_to_delete:
            if msg.image:
                msg.image.delete(save=False)
        
        # Delete the records
        messages_to_delete.delete()
            
        self.message_user(request, f"成功删除了 {count} 条消息，涉及房间: {', '.join(rooms)}")
    
    delete_all_messages_in_room.short_description = "清空所选房间的所有消息 (危险)"
