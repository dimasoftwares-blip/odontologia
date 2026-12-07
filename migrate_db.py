from flask import Flask
from db import db
from models import Usuario
import secrets
from sqlalchemy import text

def migrate_database():
    try:
        # Usar Flask y SQLAlchemy para hacer la migración
        app = Flask(__name__)
        app.secret_key = secrets.token_hex(16)
        app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:TURING@localhost/odontologia'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        db.init_app(app)
        
        with app.app_context():
            # Aumentar el tamaño de la columna password_hash usando SQLAlchemy
            try:
                db.engine.execute(text("ALTER TABLE usuario MODIFY password_hash VARCHAR(255) NOT NULL"))
                print("✓ Columna password_hash actualizada a VARCHAR(255)")
            except Exception as e:
                print(f"Info: {e} (la columna ya puede estar actualizada)")
            
            # Limpiar usuarios existentes con problemas
            try:
                Usuario.query.delete()
                db.session.commit()
                print("✓ Usuarios existentes eliminados")
            except Exception as e:
                db.session.rollback()
                print(f"Info: {e}")
            
            # Crear usuarios nuevos con hash correcto
            admin = Usuario(username='admin', rol='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            
            doctor = Usuario(username='doctor', rol='odontologo')
            doctor.set_password('doctor123')
            db.session.add(doctor)
            
            db.session.commit()
            print("✓ Usuarios creados correctamente:")
            print("  - admin / admin123 (rol: admin)")
            print("  - doctor / doctor123 (rol: odontologo)")
            
    except Exception as e:
        print(f"Error general: {e}")

if __name__ == '__main__':
    migrate_database()
