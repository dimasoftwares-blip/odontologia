#!/usr/bin/env python3
"""
Script para crear screenshots placeholder para PWA
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_screenshot(width, height, filename, title, description):
    """Crear screenshot placeholder"""
    img = Image.new('RGB', (width, height), '#f8f9fa')
    draw = ImageDraw.Draw(img)
    
    # Fondo gradiente simulado
    for y in range(height):
        color = int(255 - (y / height) * 50)
        draw.line([(0, y), (width, y)], fill=(color, color, 255))
    
    # Header simulado
    draw.rectangle([0, 0, width, 80], fill='#007bff')
    
    # Título en header
    try:
        font_title = ImageFont.truetype("arial.ttf", 24)
    except:
        font_title = ImageFont.load_default()
    
    draw.text((20, 25), "OdontoSystem", fill='white', font=font_title)
    
    # Contenido simulado
    draw.rectangle([20, 100, width-20, height-100], fill='white', outline='#dee2e6')
    
    # Texto principal
    try:
        font_large = ImageFont.truetype("arial.ttf", 48)
        font_medium = ImageFont.truetype("arial.ttf", 24)
    except:
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
    
    # Título principal
    title_y = height // 3
    draw.text((width//2 - len(title)*12, title_y), title, fill='#333', font=font_large, anchor="mm")
    
    # Descripción
    desc_y = title_y + 80
    draw.text((width//2 - len(description)*6, desc_y), description, fill='#666', font=font_medium, anchor="mm")
    
    # Elementos UI simulados
    # Botones
    btn_y = desc_y + 100
    draw.rectangle([width//2 - 100, btn_y, width//2 + 100, btn_y + 50], fill='#007bff')
    draw.text((width//2 - 30, btn_y + 15), "Comenzar", fill='white', font=font_medium)
    
    # Cards simulados
    card_width = (width - 80) // 3
    for i in range(3):
        x = 40 + i * (card_width + 20)
        y = height - 200
        draw.rectangle([x, y, x + card_width, y + 120], fill='white', outline='#dee2e6', width=2)
        draw.rectangle([x, y, x + card_width, y + 40], fill='#e9ecef')
        
        # Iconos simulados
        draw.ellipse([x + 20, y + 50, x + 60, y + 90], fill='#007bff')
        draw.text((x + 35, y + 65), "👤", font=font_medium)
    
    img.save(filename, 'PNG', optimize=True)
    print(f"Screenshot creado: {filename} ({width}x{height})")

def main():
    """Crear screenshots"""
    screenshots_dir = 'static/screenshots'
    os.makedirs(screenshots_dir, exist_ok=True)
    
    # Screenshot desktop
    create_screenshot(
        1280, 720, 
        f'{screenshots_dir}/desktop-screenshot.png',
        'Sistema Odontológico',
        'Gestión completa para consultorios dentales'
    )
    
    # Screenshot mobile
    create_screenshot(
        390, 844,
        f'{screenshots_dir}/mobile-screenshot.png', 
        'OdontoSystem',
        'En tu móvil'
    )
    
    print("Screenshots placeholder creados exitosamente!")

if __name__ == "__main__":
    main()
