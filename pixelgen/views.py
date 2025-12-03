import os
import io
from django.shortcuts import render
from django.http import HttpResponse
from .pixel_text_generator import PixelTextGenerator

# 初始化生成器
generator = PixelTextGenerator()
FONTS_DIR = os.path.join(os.path.dirname(__file__), 'fonts')
AVAILABLE_FONTS = [
    {'name': 'Ark Pixel 12px', 'filename': 'ark-pixel-12px-proportional-zh_cn.ttf'},
    {'name': 'IPix', 'filename': 'IPix.ttf'}
]

def index(request):
    return render(request, 'pixelgen/index.html', {'fonts': AVAILABLE_FONTS})

def generate(request):
    if request.method == 'POST':
        text = request.POST.get('text', 'Hello')
        pixel_size = int(request.POST.get('pixel_size', 1))
        spacing = int(request.POST.get('spacing', 1))
        line_spacing = int(request.POST.get('line_spacing', 2))
        font_filename = request.POST.get('font', AVAILABLE_FONTS[0]['filename'])
        
        # Update generator settings
        generator.pixel_size = pixel_size
        generator.spacing = spacing
        generator.line_spacing = line_spacing
        generator.font_path = os.path.join(FONTS_DIR, font_filename)
        generator.font_size = 12
        
        # Generate bitmap and image
        bitmap = generator.text_to_pixel_bitmap(text)
        pixel_img = generator.bitmap_to_pixel_image(bitmap)
        
        # Save to buffer
        img_io = io.BytesIO()
        pixel_img.save(img_io, 'PNG')
        img_io.seek(0)
        
        return HttpResponse(img_io, content_type='image/png')
    return HttpResponse(status=405)

