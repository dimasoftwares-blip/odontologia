from flask import Flask
from db import db
from models import Usuario
import secrets

# Crear aplicación Flask
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:TURING@localhost/odontologia'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def fix_database():
    with app.app_context():
        try:
            # Eliminar la tabla usuario existente y recrearla
            with db.engine.connect() as connection:
                connection.execute(db.text("DROP TABLE IF EXISTS usuario"))
                connection.commit()
            print("✓ Tabla usuario eliminada")
            
            # Crear todas las tablas con el nuevo esquema
            db.create_all()
            print("✓ Tablas recreadas con el esquema actualizado")
            
            # Crear usuarios con contraseñas correctamente hasheadas
            admin = Usuario(username='admin', rol='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            
            doctor = Usuario(username='doctor', rol='odontologo')
            doctor.set_password('doctor123')
            db.session.add(doctor)
            
            db.session.commit()
            print("✓ Usuarios creados exitosamente:")
            print("  - Usuario: admin, Contraseña: admin123, Rol: admin")
            print("  - Usuario: doctor, Contraseña: doctor123, Rol: odontologo")
            
            # Verificar los usuarios creados
            users = Usuario.query.all()
            print(f"\n✓ Total de usuarios en la base de datos: {len(users)}")
            for user in users:
                print(f"  - {user.username} ({user.rol})")
                
        except Exception as e:
            db.session.rollback()
            print(f"Error: {e}")

if __name__ == '__main__':
    fix_database()
