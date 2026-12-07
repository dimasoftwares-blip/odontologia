from flask import Flask
from db import db
from models import (Usuario, Paciente, Consulta, Cirugia, Ortodoncia, 
                   HistoriaClinica, Examen, Radiografia, Consultorio, 
                   Odontologo, ObservacionClinica)
import secrets

# Crear aplicación Flask
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:TURING@localhost/odontologia'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def recreate_with_new_schema():
    with app.app_context():
        try:
            print("🏥 Recreando base de datos con nuevo esquema...")
            
            # Lista completa de tablas en orden de eliminación (por foreign keys)
            tables_to_drop = [
                'observacion_clinica', 'examen', 'radiografia', 
                'consulta', 'cirugia', 'ortodoncia', 'historia_clinica', 
                'odontologo', 'paciente', 'consultorio', 'usuario'
            ]
            
            print("🗑️ Eliminando tablas existentes...")
            with db.engine.connect() as connection:
                for table in tables_to_drop:
                    try:
                        connection.execute(db.text(f"DROP TABLE IF EXISTS {table}"))
                        print(f"   ✓ {table}")
                    except Exception as e:
                        print(f"   - {table}: {e}")
                connection.commit()
            
            print("\n🏗️ Creando nuevo esquema...")
            db.create_all()
            print("✓ Todas las tablas creadas exitosamente")
            
            # Crear datos de prueba
            print("\n👥 Creando usuarios...")
            admin = Usuario(username='admin', rol='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            
            doctor = Usuario(username='doctor', rol='odontologo')
            doctor.set_password('doctor123')
            db.session.add(doctor)
            
            print("\n🏢 Creando consultorio de ejemplo...")
            consultorio = Consultorio(
                nombre='Clínica Dental Sonrisa',
                direccion='Av. Principal 123, Ciudad',
                telefono='555-0123',
                email='info@sonrisa.com',
                horario_atencion='Lunes a Viernes 8:00-18:00, Sábados 8:00-12:00',
                especialidades='Odontología General, Ortodoncia, Cirugía Oral, Endodoncia'
            )
            db.session.add(consultorio)
            
            db.session.commit()
            
            print("\n👨‍⚕️ Creando odontólogo de ejemplo...")
            odontologo = Odontologo(
                nombres='Juan Carlos',
                apellidos='García López',
                numero_colegiatura='COD-2024-001',
                especialidad='Odontología General',
                telefono='555-0124',
                email='dr.garcia@sonrisa.com',
                años_experiencia=10,
                consultorio_id=consultorio.id,
                usuario_id=doctor.id
            )
            db.session.add(odontologo)
            
            print("\n🧑‍🤝‍🧑 Creando paciente de ejemplo...")
            paciente = Paciente(
                nombre='Ana María',
                apellido='Rodríguez',
                cedula='12345678',
                fecha_nacimiento='1990-05-15',
                telefono='555-9876',
                email='ana.rodriguez@email.com',
                direccion='Calle Falsa 456',
                ocupacion='Ingeniera',
                estado_civil='Soltera',
                contacto_emergencia='Carlos Rodríguez (Hermano)',
                telefono_emergencia='555-9877',
                alergias='Penicilina',
                medicamentos_actuales='Ninguno',
                enfermedades_sistemicas='Ninguna'
            )
            db.session.add(paciente)
            
            db.session.commit()
            
            print("\n📋 Creando historia clínica de ejemplo...")
            historia = HistoriaClinica(
                paciente_id=paciente.id,
                odontologo_id=odontologo.id,
                motivo_consulta='Dolor en muela del juicio',
                antecedentes_personales='Sin antecedentes médicos relevantes',
                antecedentes_familiares='Diabetes en línea materna',
                examen_clinico='Inflamación en sector posterior derecho',
                diagnostico_principal='Pericoronaritis del tercer molar inferior derecho',
                plan_tratamiento='Limpieza y evaluación para extracción'
            )
            db.session.add(historia)
            
            db.session.commit()
            
            print("\n✓ Base de datos recreada exitosamente con datos de prueba!")
            print("\n📊 Resumen:")
            print(f"   - Usuarios: {Usuario.query.count()}")
            print(f"   - Consultorios: {Consultorio.query.count()}")
            print(f"   - Odontólogos: {Odontologo.query.count()}")
            print(f"   - Pacientes: {Paciente.query.count()}")
            print(f"   - Historias clínicas: {HistoriaClinica.query.count()}")
            
            print("\n🔐 Credenciales de acceso:")
            print("   - admin / admin123 (Administrador)")
            print("   - doctor / doctor123 (Odontólogo)")
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error: {e}")

if __name__ == '__main__':
    recreate_with_new_schema()
