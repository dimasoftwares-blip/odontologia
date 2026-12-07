from flask import Flask
from db import db
from models import Usuario
import secrets

# Crear una instancia temporal de Flask para inicializar la base de datos
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:TURING@localhost/odontologia'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def init_users():
    with app.app_context():
        # Crear las tablas si no existen
        db.create_all()
        
        # Verificar si ya existe un usuario admin
        admin_user = Usuario.query.filter_by(username='admin').first()
        if not admin_user:
            # Crear usuario administrador
            admin = Usuario(username='admin', rol='admin')
            admin.set_password('admin123')  # Cambiar por una contraseña segura
            db.session.add(admin)
            print("Usuario admin creado con contraseña: admin123")
        else:
            print("Usuario admin ya existe")
        
        # Verificar si ya existe un usuario odontologo
        doc_user = Usuario.query.filter_by(username='doctor').first()
        if not doc_user:
            # Crear usuario odontólogo
            doctor = Usuario(username='doctor', rol='odontologo')
            doctor.set_password('doctor123')  # Cambiar por una contraseña segura
            db.session.add(doctor)
            print("Usuario doctor creado con contraseña: doctor123")
        else:
            print("Usuario doctor ya existe")
        
        try:
            db.session.commit()
            print("Usuarios inicializados correctamente")
        except Exception as e:
            db.session.rollback()
            print(f"Error al crear usuarios: {e}")
        
        # Mostrar todos los usuarios
        print("\nUsuarios en la base de datos:")
        users = Usuario.query.all()
        for user in users:
            print(f"- Usuario: {user.username}, Rol: {user.rol}")

if __name__ == '__main__':
    init_users()
