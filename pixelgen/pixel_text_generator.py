#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文字转像素字生成器
生成透明底色的像素字图片，适用于bluemarble插件
"""

import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np


class PixelTextGenerator:
    def __init__(self, font_path=None, font_size=12):
        self.pixel_size = 1  # 像素块大小 (缩放倍数)
        self.spacing = 1     # 字符间距
        self.line_spacing = 2  # 行间距
        self.font_path = font_path
        self.font_size = font_size

    def create_pixel_font_bitmap(self, char, font_size=None):
        """创建单个字符的位图（更稳定版本）"""
        if font_size is None:
            font_size = self.font_size

        # 尝试使用指定字体或系统字体
        try:
            if self.font_path and os.path.exists(self.font_path):
                font = ImageFont.truetype(self.font_path, font_size)
            else:
                font = ImageFont.truetype("simhei.ttf", font_size)
        except:
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()

        # 使用 font.getmask 获取字符像素掩码，避免抗锯齿带来的空洞问题
        mask = font.getmask(char, mode="L")
        if mask.size[0] == 0 or mask.size[1] == 0:
            # 空白字符（如空格）直接返回空位图
            bitmap = np.zeros((font_size, font_size), dtype=np.uint8)
            return bitmap, bitmap.shape[1], bitmap.shape[0]

        # 将 mask 转成 Image，再转 numpy
        img = Image.new("L", mask.size, 0)
        img.putdata(list(mask))

        bitmap = np.array(img)

        # 可以适当降低阈值，比如 64，减少断裂
        bitmap = (bitmap > 112).astype(np.uint8)

        h, w = bitmap.shape
        return bitmap, w, h
        
    # def create_pixel_font_bitmap(self, char, font_size=16):
    #     """创建单个字符的位图"""
    #     # 创建临时图像来渲染字符
    #     temp_size = font_size * 2
    #     temp_img = Image.new('L', (temp_size, temp_size), color=0)
    #     draw = ImageDraw.Draw(temp_img)
        
    #     # 尝试使用系统字体
    #     try:
    #         # Windows系统字体
    #         font = ImageFont.truetype("simhei.ttf", font_size)
    #     except:
    #         try:
    #             font = ImageFont.truetype("arial.ttf", font_size)
    #         except:
    #             # 使用默认字体
    #             font = ImageFont.load_default()
        
    #     # 获取文字边界框
    #     bbox = draw.textbbox((0, 0), char, font=font)
    #     char_width = bbox[2] - bbox[0]
    #     char_height = bbox[3] - bbox[1]
        
    #     # 创建合适大小的图像
    #     img = Image.new('L', (char_width + 4, char_height + 4), color=0)
    #     draw = ImageDraw.Draw(img)
    #     draw.text((2, 2), char, font=font, fill=255)
        
    #     # 转换为numpy数组
    #     bitmap = np.array(img)
        
    #     # 二值化处理
    #     bitmap = (bitmap > 64).astype(np.uint8)
        
    #     return bitmap, char_width + 4, char_height + 4
    
    def text_to_pixel_bitmap(self, text, max_width=None):
        """将文本转换为像素位图"""
        # 统一换行符，避免 \r 被当做字符渲染
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        lines = text.split('\n')
        all_bitmaps = []
        line_heights = []
        line_widths = []
        
        for line in lines:
            if not line.strip():
                # 空行处理
                all_bitmaps.append([])
                line_heights.append(16)
                line_widths.append(0)
                continue

            # 先收集本行所有字符的原始位图，找出最大高度用于基线对齐
            raw_bitmaps = []
            max_height = 0
            for char in line:
                char_bitmap, char_w, char_h = self.create_pixel_font_bitmap(char)
                raw_bitmaps.append((char_bitmap, char_w, char_h))
                max_height = max(max_height, char_h)

            line_bitmaps = []
            line_width = 0
            for char_bitmap, char_w, char_h in raw_bitmaps:
                # 在上方补空白，使所有字符在这一行内“底对齐”到同一基线
                pad_top = max_height - char_h
                if pad_top > 0:
                    padded = np.zeros((max_height, char_w), dtype=np.uint8)
                    padded[pad_top:, :] = char_bitmap
                else:
                    padded = char_bitmap

                line_bitmaps.append(padded)
                line_width += char_w + self.spacing

            all_bitmaps.append(line_bitmaps)
            line_heights.append(max_height)
            line_widths.append(line_width)
        
        # 计算总尺寸
        total_width = max(line_widths) if line_widths else 0
        if line_heights:
            total_height = sum(line_heights) + self.line_spacing * (len(line_heights) - 1)
        else:
            total_height = 0
        
        # 创建最终位图
        final_bitmap = np.zeros((total_height, total_width), dtype=np.uint8)
        
        y_offset = 0
        for line_bitmaps, line_height in zip(all_bitmaps, line_heights):
            if not line_bitmaps:  # 空行
                y_offset += line_height + self.line_spacing
                continue
                
            x_offset = 0
            for char_bitmap in line_bitmaps:
                h, w = char_bitmap.shape
                final_bitmap[y_offset:y_offset + h, x_offset:x_offset + w] = char_bitmap
                x_offset += w + self.spacing
            
            y_offset += line_height + self.line_spacing
        
        return final_bitmap
    
    def bitmap_to_pixel_image(self, bitmap):
        """将位图转换为像素化图像"""
        h, w = bitmap.shape
        
        # 创建像素化图像 (RGBA格式，支持透明度)
        pixel_img = Image.new('RGBA', (w * self.pixel_size, h * self.pixel_size), (0, 0, 0, 0))
        pixels = pixel_img.load()
        
        for y in range(h):
            for x in range(w):
                if bitmap[y, x] > 0:
                    # 绘制像素块 (黑色)
                    for py in range(self.pixel_size):
                        for px in range(self.pixel_size):
                            img_x = x * self.pixel_size + px
                            img_y = y * self.pixel_size + py
                            pixels[img_x, img_y] = (0, 0, 0, 255)
        
        return pixel_img
    
    def generate_pixel_text(self, text, output_path, pixel_size=8, spacing=1, line_spacing=2):
        """生成像素字图片"""
        self.pixel_size = pixel_size
        self.spacing = spacing
        self.line_spacing = line_spacing
        
        print(f"正在生成文字: {text}")
        
        # 转换为位图
        bitmap = self.text_to_pixel_bitmap(text)
        print(f"位图尺寸: {bitmap.shape}")
        
        # 转换为像素图像
        pixel_img = self.bitmap_to_pixel_image(bitmap)
        print(f"最终图像尺寸: {pixel_img.size}")
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 保存为PNG格式 (支持透明度)
        pixel_img.save(output_path, 'PNG')
        print(f"已保存到: {output_path}")
        
        return pixel_img


def main():
    """主函数"""
    generator = PixelTextGenerator()
    
    # 示例用法
    examples = [
        ("Hello World", "output/hello_world.png"),
        ("像素字测试", "output/pixel_text_test.png"),
        ("Bluemarble\nPlugin", "output/bluemarble_plugin.png"),
        ("ABCD\n1234", "output/abcd_1234.png")
    ]
    
    print("=== 像素字生成器 ===")
    print("生成透明底色的像素字图片")
    print()
    
    for text, output_path in examples:
        print(f"正在生成: {text.replace(chr(10), '\\n')}")
        try:
            generator.generate_pixel_text(text, output_path)
            print("✓ 生成成功")
        except Exception as e:
            print(f"✗ 生成失败: {e}")
        print()


if __name__ == "__main__":
    main()
