from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import ChatMessage
import json
from PIL import Image
import io
from django.core.files.base import ContentFile

def index(request):
    if request.method == 'POST':
        room = request.POST.get('room_name')
        nickname = request.POST.get('nickname')
        if room and nickname:
            request.session['nickname'] = nickname
            return redirect('chat:room', room_name=room)
    return render(request, 'chat/index.html')

def room(request, room_name):
    nickname = request.session.get('nickname', 'Guest')
    return render(request, 'chat/room.html', {
        'room_name': room_name,
        'nickname': nickname
    })

@require_POST
def send_message(request):
    try:
        # Handle both JSON (text only) and Multipart (text + image)
        if request.content_type == 'application/json':
            data = json.loads(request.body)
            room_name = data.get('room_name')
            nickname = data.get('nickname')
            content = data.get('content')
            image_file = None
        else:
            room_name = request.POST.get('room_name')
            nickname = request.POST.get('nickname')
            content = request.POST.get('content', '')
            image_file = request.FILES.get('image')

        if not room_name or not nickname:
            return JsonResponse({'status': 'error', 'message': 'Missing room or nickname'}, status=400)
            
        if not content and not image_file:
            return JsonResponse({'status': 'error', 'message': 'Empty message'}, status=400)

        # Process Image
        processed_image = None
        if image_file:
            try:
                img = Image.open(image_file)
                
                # Convert to RGB if necessary
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                
                # Resize if too large (max 800px)
                max_size = (800, 800)
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Save to buffer
                buffer = io.BytesIO()
                img.save(buffer, format='JPEG', quality=85)
                
                # Create ContentFile
                file_name = f"chat_{room_name}_{nickname}.jpg"
                processed_image = ContentFile(buffer.getvalue(), name=file_name)
            except Exception as e:
                return JsonResponse({'status': 'error', 'message': f'Image processing failed: {str(e)}'}, status=400)

        ChatMessage.objects.create(
            room_name=room_name,
            nickname=nickname,
            content=content,
            image=processed_image
        )
        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

def get_messages(request, room_name):
    last_id = request.GET.get('last_id', 0)
    messages = ChatMessage.objects.filter(
        room_name=room_name,
        id__gt=last_id
    ).order_by('created_at')
    
    # Manually construct list to include image URL
    msg_list = []
    for msg in messages:
        msg_data = {
            'id': msg.id,
            'nickname': msg.nickname,
            'content': msg.content,
            'created_at': msg.created_at,
            'image_url': msg.image.url if msg.image else None
        }
        msg_list.append(msg_data)
    
    return JsonResponse({'messages': msg_list})
