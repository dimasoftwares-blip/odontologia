from flask import Flask
from db import db
from models import Usuario, Paciente, Consulta, Cirugia, Ortodoncia, HistoriaClinica, Examen, Radiografia
import secrets

# Crear aplicación Flask
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:TURING@localhost/odontologia'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def recreate_all_tables():
    with app.app_context():
        try:
            print("Eliminando todas las tablas existentes...")
            
            # Lista de tablas a eliminar en el orden correcto (por las foreign keys)
            tables_to_drop = [
                'examen', 'radiografia', 
                'consulta', 'cirugia', 'ortodoncia', 
                'historia_clinica', 
                'paciente', 
                'usuario'
            ]
            
            with db.engine.connect() as connection:
                for table in tables_to_drop:
                    try:
                        connection.execute(db.text(f"DROP TABLE IF EXISTS {table}"))
                        print(f"   ✓ Tabla {table} eliminada")
                    except Exception as e:
                        print(f"   - Tabla {table}: {e}")
                connection.commit()
            
            print("\n✓ Todas las tablas eliminadas")
            
            # Recrear todas las tablas con el esquema actualizado
            print("\nCreando todas las tablas con el nuevo esquema...")
            db.create_all()
            print("✓ Todas las tablas recreadas exitosamente")
            
            # Crear usuarios de prueba
            print("\nCreando usuarios de prueba...")
            
            admin = Usuario(username='admin', rol='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            
            doctor = Usuario(username='doctor', rol='odontologo')
            doctor.set_password('doctor123')
            db.session.add(doctor)
            
            db.session.commit()
            
            print("✓ Usuarios creados:")
            print("  - admin / admin123 (rol: admin)")
            print("  - doctor / doctor123 (rol: odontologo)")
            
            # Verificar el esquema
            print("\nVerificando que las consultas funcionen...")
            pacientes = Paciente.query.count()
            consultas = Consulta.query.count()
            cirugias = Cirugia.query.count()
            ortodoncias = Ortodoncia.query.count()
            
            print(f"✓ Contadores funcionando correctamente:")
            print(f"  - Pacientes: {pacientes}")
            print(f"  - Consultas: {consultas}")
            print(f"  - Cirugías: {cirugias}")
            print(f"  - Ortodoncias: {ortodoncias}")
            
            print("\n🎉 ¡Base de datos recreada exitosamente!")
            print("\nPuedes hacer login con:")
            print("  Usuario: admin, Contraseña: admin123")
            print("  Usuario: doctor, Contraseña: doctor123")
                
        except Exception as e:
            db.session.rollback()
            print(f"Error: {e}")

if __name__ == '__main__':
    recreate_all_tables()
