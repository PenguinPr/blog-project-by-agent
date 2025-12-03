import os
from django.core.management.base import BaseCommand
from django.conf import settings
from chat.models import ChatMessage

class Command(BaseCommand):
    help = 'Deletes image files from media/chat_images/ that are not associated with any ChatMessage'

    def handle(self, *args, **options):
        chat_images_dir = os.path.join(settings.MEDIA_ROOT, 'chat_images')
        
        if not os.path.exists(chat_images_dir):
            self.stdout.write(self.style.SUCCESS('Chat images directory does not exist. Nothing to clean.'))
            return

        # Get all image filenames from the database
        # The image field stores the path relative to MEDIA_ROOT, e.g., 'chat_images/filename.jpg'
        db_images = set()
        messages_with_images = ChatMessage.objects.exclude(image='').exclude(image__isnull=True)
        
        for msg in messages_with_images:
            if msg.image:
                # We only care about the filename to compare with os.listdir of the chat_images directory
                db_images.add(os.path.basename(msg.image.name))

        # Scan the directory
        try:
            files_on_disk = set(os.listdir(chat_images_dir))
        except OSError as e:
            self.stdout.write(self.style.ERROR(f'Error reading directory {chat_images_dir}: {e}'))
            return
        
        # Identify orphans (files on disk that are not in the database)
        orphans = files_on_disk - db_images
        
        count = 0
        for filename in orphans:
            file_path = os.path.join(chat_images_dir, filename)
            # Ensure we are only deleting files, not directories (though there shouldn't be any)
            if os.path.isfile(file_path):
                try:
                    os.remove(file_path)
                    self.stdout.write(f'Deleted orphaned file: {filename}')
                    count += 1
                except OSError as e:
                    self.stdout.write(self.style.ERROR(f'Error deleting {filename}: {e}'))

        self.stdout.write(self.style.SUCCESS(f'Successfully deleted {count} orphaned images.'))
