from flask import Flask
from db import db
from models import Usuario, Paciente, Consulta, Cirugia, Ortodoncia
import secrets

# Crear aplicación Flask
app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:TURING@localhost/odontologia'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def test_dashboard_queries():
    with app.app_context():
        try:
            print("Probando consultas del dashboard...")
            
            # Probar cada consulta individualmente
            print("1. Consultando usuarios...")
            users = Usuario.query.all()
            print(f"   ✓ Usuarios encontrados: {len(users)}")
            
            print("2. Consultando pacientes...")
            try:
                pacientes = Paciente.query.count()
                print(f"   ✓ Pacientes: {pacientes}")
            except Exception as e:
                print(f"   ✗ Error en pacientes: {e}")
                
            print("3. Consultando consultas...")
            try:
                consultas = Consulta.query.count()
                print(f"   ✓ Consultas: {consultas}")
            except Exception as e:
                print(f"   ✗ Error en consultas: {e}")
                
            print("4. Consultando cirugías...")
            try:
                cirugias = Cirugia.query.count()
                print(f"   ✓ Cirugías: {cirugias}")
            except Exception as e:
                print(f"   ✗ Error en cirugías: {e}")
                
            print("5. Consultando ortodoncias...")
            try:
                ortodoncias = Ortodoncia.query.count()
                print(f"   ✓ Ortodoncias: {ortodoncias}")
            except Exception as e:
                print(f"   ✗ Error en ortodoncias: {e}")
                
            print("\n6. Probando consulta de usuario específico...")
            try:
                usuario = Usuario.query.get(1)  # Suponiendo que el ID 1 existe
                if usuario:
                    print(f"   ✓ Usuario encontrado: {usuario.username}")
                else:
                    print("   ✗ Usuario con ID 1 no encontrado")
            except Exception as e:
                print(f"   ✗ Error consultando usuario: {e}")
                
            print("\n✓ Todas las pruebas completadas")
            
        except Exception as e:
            print(f"Error general: {e}")

if __name__ == '__main__':
    test_dashboard_queries()
