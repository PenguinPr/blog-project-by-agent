from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from chat.models import ChatMessage

class Command(BaseCommand):
    help = 'Deletes messages from chat rooms that have been inactive for more than 3 days'

    def handle(self, *args, **options):
        # 定义3天前的时间点
        cutoff_time = timezone.now() - timedelta(days=3)
        
        # 1. 找出最近3天内有活跃（有新消息）的房间名
        active_rooms = ChatMessage.objects.filter(
            created_at__gte=cutoff_time
        ).values_list('room_name', flat=True).distinct()
        
        # 2. 找出那些不在活跃列表中的房间的所有消息
        # 即：如果一个房间的所有消息都早于3天前，那么这个房间被视为“无活跃”，其内容将被清空
        messages_to_delete = ChatMessage.objects.exclude(
            room_name__in=active_rooms
        )

        # 3. 清理图片文件
        for msg in messages_to_delete:
            if msg.image:
                # delete(save=False) 确保只删除文件，不触发模型保存
                msg.image.delete(save=False)

        # 4. 执行数据库删除
        deleted_count, _ = messages_to_delete.delete()
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully deleted {deleted_count} messages and associated images from inactive rooms.')
        )
