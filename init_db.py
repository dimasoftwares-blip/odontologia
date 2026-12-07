#!/usr/bin/env python3
"""
Script para inicializar la base de datos del sistema odontológico.
Crea las tablas y agrega un usuario administrador por defecto.
"""

from app import app, db
from models import Usuario
from datetime import datetime

def init_database():
    """Inicializa la base de datos y crea un usuario administrador por defecto."""
    
    with app.app_context():
        try:
            # Crear todas las tablas
            print("Creando tablas de la base de datos...")
            db.create_all()
            print("✅ Tablas creadas exitosamente.")
            
            # Verificar si ya existe un usuario administrador
            admin_existente = Usuario.query.filter_by(username='admin').first()
            
            if not admin_existente:
                # Crear usuario administrador por defecto
                print("Creando usuario administrador por defecto...")
                admin = Usuario(
                    username='admin',
                    rol='admin'
                )
                admin.set_password('admin123')  # Cambiar en producción
                
                db.session.add(admin)
                db.session.commit()
                
                print("✅ Usuario administrador creado exitosamente.")
                print("📋 Credenciales de acceso:")
                print("   Usuario: admin")
                print("   Contraseña: admin123")
                print("   ⚠️  ¡IMPORTANTE! Cambia estas credenciales en producción.")
                
            else:
                print("ℹ️  El usuario administrador ya existe.")
                
            # Crear usuario odontólogo de ejemplo
            odontologo_existente = Usuario.query.filter_by(username='doctor').first()
            
            if not odontologo_existente:
                print("Creando usuario odontólogo de ejemplo...")
                doctor = Usuario(
                    username='doctor',
                    rol='odontologo'
                )
                doctor.set_password('doctor123')  # Cambiar en producción
                
                db.session.add(doctor)
                db.session.commit()
                
                print("✅ Usuario odontólogo creado exitosamente.")
                print("📋 Credenciales del odontólogo:")
                print("   Usuario: doctor")
                print("   Contraseña: doctor123")
                
            else:
                print("ℹ️  El usuario odontólogo ya existe.")
                
            print("\n🎉 Base de datos inicializada correctamente.")
            print("🚀 Puedes ejecutar la aplicación con: python app.py")
            
        except Exception as e:
            print(f"❌ Error al inicializar la base de datos: {str(e)}")
            print("📝 Verificaciones:")
            print("   1. ¿Está MySQL ejecutándose?")
            print("   2. ¿Existe la base de datos 'odontologia'?")
            print("   3. ¿Son correctas las credenciales en app.py?")
            return False
            
    return True

if __name__ == '__main__':
    print("🏥 Sistema Odontológico - Inicialización de Base de Datos")
    print("=" * 55)
    
    success = init_database()
    
    if success:
        print("\n✨ ¡Todo listo! La aplicación está configurada y lista para usar.")
    else:
        print("\n💥 Hubo errores durante la inicialización.")
        print("   Revisa la configuración y vuelve a intentar.")
