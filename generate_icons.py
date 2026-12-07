#!/usr/bin/env python3
"""
Script para generar iconos PNG para la PWA OdontoSystem
"""

try:
    from PIL import Image, ImageDraw, ImageFont
    import os
    
    def create_icon(size, filename):
        """Crear un icono PNG del tamaño especificado"""
        # Crear imagen con fondo azul
        img = Image.new('RGB', (size, size), '#007bff')
        draw = ImageDraw.Draw(img)
        
        # Dibujar círculo de fondo
        margin = size // 20
        draw.ellipse([margin, margin, size-margin, size-margin], fill='#007bff', outline='#0056b3', width=max(1, size//64))
        
        # Dibujar diente simplificado
        center = size // 2
        tooth_width = size // 4
        tooth_height = size // 2
        
        # Diente principal (rectángulo con bordes redondeados aproximados)
        tooth_x1 = center - tooth_width // 2
        tooth_y1 = size // 4
        tooth_x2 = center + tooth_width // 2
        tooth_y2 = tooth_y1 + tooth_height
        
        draw.rectangle([tooth_x1, tooth_y1, tooth_x2, tooth_y2], fill='white', outline='#e6f3ff')
        
        # Corona del diente (elipse)
        crown_y = tooth_y1 + tooth_height // 6
        draw.ellipse([tooth_x1, crown_y - tooth_height//8, tooth_x2, crown_y + tooth_height//8], 
                    fill='#f8f9fa', outline='#e6f3ff')
        
        # Cruz médica pequeña
        cross_size = size // 8
        cross_x = center + tooth_width // 2 + size // 10
        cross_y = size // 3
        
        # Fondo de la cruz
        draw.ellipse([cross_x - cross_size, cross_y - cross_size, 
                     cross_x + cross_size, cross_y + cross_size], 
                    fill='white', outline='#28a745')
        
        # Cruz
        cross_thickness = max(1, cross_size // 4)
        # Horizontal
        draw.rectangle([cross_x - cross_size//2, cross_y - cross_thickness//2,
                       cross_x + cross_size//2, cross_y + cross_thickness//2], fill='#28a745')
        # Vertical
        draw.rectangle([cross_x - cross_thickness//2, cross_y - cross_size//2,
                       cross_x + cross_thickness//2, cross_y + cross_size//2], fill='#28a745')
        
        # Intentar agregar texto si el tamaño es suficiente
        if size >= 128:
            try:
                # Intentar usar una fuente del sistema
                font_size = max(8, size // 16)
                try:
                    font = ImageFont.truetype("arial.ttf", font_size)
                except:
                    try:
                        font = ImageFont.truetype("Arial.ttf", font_size)
                    except:
                        font = ImageFont.load_default()
                
                text = "OS"  # OdontoSystem abreviado
                
                # Obtener dimensiones del texto
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                text_x = center - text_width // 2
                text_y = size - size // 5 - text_height // 2
                
                draw.text((text_x, text_y), text, fill='white', font=font)
                
            except Exception as e:
                print(f"No se pudo agregar texto al icono de {size}x{size}: {e}")
        
        # Guardar imagen
        img.save(filename, 'PNG', optimize=True)
        print(f"Icono creado: {filename} ({size}x{size})")
        
    def main():
        """Función principal"""
        # Crear directorio de iconos si no existe
        icons_dir = 'static/icons'
        os.makedirs(icons_dir, exist_ok=True)
        
        # Tamaños de iconos requeridos
        sizes = [72, 96, 128, 144, 152, 192, 384, 512]
        
        print("Generando iconos para PWA OdontoSystem...")
        
        for size in sizes:
            filename = f'{icons_dir}/icon-{size}x{size}.png'
            try:
                create_icon(size, filename)
            except Exception as e:
                print(f"Error creando icono {size}x{size}: {e}")
        
        print("¡Iconos generados exitosamente!")
        print("\nSi deseas iconos más profesionales, puedes:")
        print("1. Reemplazar los archivos PNG generados con iconos diseñados profesionalmente")
        print("2. Usar herramientas online como favicon.io o realfavicongenerator.net")
        print("3. Usar el archivo icon-base.svg como base para crear iconos personalizados")
        
    if __name__ == "__main__":
        main()
        
except ImportError:
    print("PIL (Pillow) no está instalado.")
    print("Para instalar PIL: pip install Pillow")
    print("\nAlternativamente, puedes:")
    print("1. Usar herramientas online para generar iconos")
    print("2. Crear iconos manualmente y guardarlos en static/icons/")
    print("3. Los iconos necesarios son:")
    sizes = [72, 96, 128, 144, 152, 192, 384, 512]
    for size in sizes:
        print(f"   - icon-{size}x{size}.png")
except Exception as e:
    print(f"Error: {e}")
