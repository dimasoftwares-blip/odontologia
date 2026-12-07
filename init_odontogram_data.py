#!/usr/bin/env python3
"""
Script para inicializar datos básicos del odontograma
Ejecutar una sola vez para crear dientes y estados dentales base
"""

from app import app
from db import db
from models_advanced import Diente, EstadoDental

def init_dientes():
    """Inicializar catálogo de dientes permanentes"""
    print("Inicializando catálogo de dientes...")
    
    # Verificar si ya existen dientes
    if Diente.query.count() > 0:
        print("Ya existen dientes en la base de datos")
        return
    
    # Dientes permanentes - Numeración internacional (FDI)
    dientes_permanentes = [
        # Cuadrante 1 - Superior derecho (18-11)
        (18, "Tercer molar", 1, "permanente", "superior", "derecho"),
        (17, "Segundo molar", 1, "permanente", "superior", "derecho"),
        (16, "Primer molar", 1, "permanente", "superior", "derecho"),
        (15, "Segundo premolar", 1, "permanente", "superior", "derecho"),
        (14, "Primer premolar", 1, "permanente", "superior", "derecho"),
        (13, "Canino", 1, "permanente", "superior", "derecho"),
        (12, "Incisivo lateral", 1, "permanente", "superior", "derecho"),
        (11, "Incisivo central", 1, "permanente", "superior", "derecho"),
        
        # Cuadrante 2 - Superior izquierdo (21-28)
        (21, "Incisivo central", 2, "permanente", "superior", "izquierdo"),
        (22, "Incisivo lateral", 2, "permanente", "superior", "izquierdo"),
        (23, "Canino", 2, "permanente", "superior", "izquierdo"),
        (24, "Primer premolar", 2, "permanente", "superior", "izquierdo"),
        (25, "Segundo premolar", 2, "permanente", "superior", "izquierdo"),
        (26, "Primer molar", 2, "permanente", "superior", "izquierdo"),
        (27, "Segundo molar", 2, "permanente", "superior", "izquierdo"),
        (28, "Tercer molar", 2, "permanente", "superior", "izquierdo"),
        
        # Cuadrante 3 - Inferior izquierdo (31-38)
        (31, "Incisivo central", 3, "permanente", "inferior", "izquierdo"),
        (32, "Incisivo lateral", 3, "permanente", "inferior", "izquierdo"),
        (33, "Canino", 3, "permanente", "inferior", "izquierdo"),
        (34, "Primer premolar", 3, "permanente", "inferior", "izquierdo"),
        (35, "Segundo premolar", 3, "permanente", "inferior", "izquierdo"),
        (36, "Primer molar", 3, "permanente", "inferior", "izquierdo"),
        (37, "Segundo molar", 3, "permanente", "inferior", "izquierdo"),
        (38, "Tercer molar", 3, "permanente", "inferior", "izquierdo"),
        
        # Cuadrante 4 - Inferior derecho (41-48)
        (41, "Incisivo central", 4, "permanente", "inferior", "derecho"),
        (42, "Incisivo lateral", 4, "permanente", "inferior", "derecho"),
        (43, "Canino", 4, "permanente", "inferior", "derecho"),
        (44, "Primer premolar", 4, "permanente", "inferior", "derecho"),
        (45, "Segundo premolar", 4, "permanente", "inferior", "derecho"),
        (46, "Primer molar", 4, "permanente", "inferior", "derecho"),
        (47, "Segundo molar", 4, "permanente", "inferior", "derecho"),
        (48, "Tercer molar", 4, "permanente", "inferior", "derecho"),
    ]
    
    for numero, nombre, cuadrante, tipo_denticion, posicion, lado in dientes_permanentes:
        diente = Diente(
            numero=numero,
            nombre=nombre,
            cuadrante=cuadrante,
            tipo_denticion=tipo_denticion,
            posicion=posicion,
            lado=lado
        )
        db.session.add(diente)
    
    print(f"Añadidos {len(dientes_permanentes)} dientes permanentes")

def init_estados_dentales():
    """Inicializar estados dentales básicos"""
    print("Inicializando estados dentales...")
    
    # Verificar si ya existen estados
    if EstadoDental.query.count() > 0:
        print("Ya existen estados dentales en la base de datos")
        return
    
    estados_dentales = [
        ("SANO", "Sano", "Diente en perfecto estado", "#90EE90", "fas fa-check", "normal"),
        ("CARIES", "Caries", "Caries dental", "#8B4513", "fas fa-circle-xmark", "patologia"),
        ("OBTURADO", "Obturado", "Diente con obturación", "#C0C0C0", "fas fa-circle", "restauracion"),
        ("CORONA", "Corona", "Diente con corona", "#FFD700", "fas fa-crown", "protesis"),
        ("ENDOD", "Endodoncia", "Diente con endodoncia", "#FF6347", "fas fa-tooth", "endodoncia"),
        ("EXTRAC", "Extraído", "Diente extraído", "#FF0000", "fas fa-times", "cirugia"),
        ("IMPLANT", "Implante", "Implante dental", "#4682B4", "fas fa-screwdriver", "protesis"),
        ("AUSENTE", "Ausente", "Diente ausente (congénito)", "#FFFF00", "fas fa-question", "anomalia"),
        ("FRACTURA", "Fracturado", "Diente fracturado", "#FF4500", "fas fa-exclamation-triangle", "trauma"),
        ("MOBILITY", "Movilidad", "Diente con movilidad", "#FFA500", "fas fa-arrows-alt", "periodontal"),
        ("GINGIVITIS", "Gingivitis", "Inflamación gingival", "#FF69B4", "fas fa-exclamation", "periodontal"),
        ("CALCULUS", "Cálculo", "Presencia de cálculo", "#808080", "fas fa-square", "periodontal"),
        ("TEMP_OBTU", "Obturación Temporal", "Obturación temporal", "#DDA0DD", "fas fa-clock", "restauracion"),
        ("RETENIDO", "Retenido", "Diente retenido", "#20B2AA", "fas fa-arrow-down", "anomalia"),
        ("SUPERNUMERARIO", "Supernumerario", "Diente supernumerario", "#32CD32", "fas fa-plus", "anomalia")
    ]
    
    for codigo, nombre, descripcion, color_hex, icono, categoria in estados_dentales:
        estado = EstadoDental(
            codigo=codigo,
            nombre=nombre,
            descripcion=descripcion,
            color_hex=color_hex,
            icono=icono,
            categoria=categoria
        )
        db.session.add(estado)
    
    print(f"Añadidos {len(estados_dentales)} estados dentales")

def main():
    """Función principal"""
    print("🦷 Inicializando datos del odontograma...")
    
    with app.app_context():
        try:
            # Crear tablas si no existen
            db.create_all()
            
            # Inicializar dientes
            init_dientes()
            
            # Inicializar estados dentales
            init_estados_dentales()
            
            # Confirmar cambios
            db.session.commit()
            
            print("✅ Datos del odontograma inicializados exitosamente")
            
            # Mostrar resumen
            total_dientes = Diente.query.count()
            total_estados = EstadoDental.query.count()
            
            print(f"📊 Resumen:")
            print(f"   - Dientes: {total_dientes}")
            print(f"   - Estados dentales: {total_estados}")
            
        except Exception as e:
            print(f"❌ Error al inicializar datos: {str(e)}")
            db.session.rollback()
            return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 ¡Listo! Ahora puedes usar el odontograma digital.")
    else:
        print("\n💥 Hubo errores durante la inicialización.")
