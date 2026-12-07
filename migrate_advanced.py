from flask import Flask
from db import db
import sys
import os

# Configuración de la aplicación
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:TURING@localhost/odontologia'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Importar todos los modelos existentes
from models import (Usuario, Paciente, Consulta, Cirugia, Ortodoncia, 
                   HistoriaClinica, Examen, Radiografia, Consultorio, 
                   Odontologo, ObservacionClinica)

# Importar los nuevos modelos avanzados
from models_advanced import (InteraccionPaciente, Recordatorio, Diente, EstadoDental, 
                            Odontograma, DetalleOdontograma, PlanTratamiento, FaseTratamiento,
                            TratamientoFoto, AlertaMedica, ProcedimientoTemplate, CitaEspera,
                            ConfiguracionReporte, MetricaFinanciera, IntegracionCalendario,
                            init_advanced_data)

def crear_tablas_avanzadas():
    """Crea las nuevas tablas para las funcionalidades avanzadas"""
    print("🚀 Iniciando migración de tablas avanzadas...")
    
    try:
        with app.app_context():
            # Crear todas las tablas (solo creará las que no existan)
            db.create_all()
            print("✅ Tablas creadas exitosamente")
            
            # Inicializar datos básicos
            inicializar_datos_basicos()
            print("✅ Datos básicos inicializados")
            
    except Exception as e:
        print(f"❌ Error durante la migración: {str(e)}")
        return False
    
    return True

def inicializar_datos_basicos():
    """Inicializa los datos básicos para las nuevas funcionalidades"""
    
    # Verificar si ya existen datos para evitar duplicados
    if EstadoDental.query.count() > 0:
        print("ℹ️ Los datos básicos ya están inicializados")
        return
    
    estados_basicos, dientes_permanentes = init_advanced_data()
    
    # Insertar estados dentales
    print("🦷 Creando estados dentales...")
    for estado_data in estados_basicos:
        estado = EstadoDental(**estado_data)
        db.session.add(estado)
    
    # Insertar dientes permanentes
    print("🦷 Creando catálogo de dientes...")
    for diente_data in dientes_permanentes:
        diente = Diente(**diente_data)
        db.session.add(diente)
    
    # Crear algunas plantillas de procedimientos básicas
    print("📋 Creando plantillas de procedimientos...")
    plantillas_basicas = [
        {
            'nombre': 'Limpieza Dental',
            'categoria': 'profilaxis',
            'descripcion': 'Limpieza y profilaxis dental rutinaria',
            'duracion_estimada': 30,
            'costo_base': 50000,
            'pasos_procedimiento': [
                'Evaluación inicial',
                'Remoción de placa y sarro',
                'Pulido dental',
                'Aplicación de flúor',
                'Recomendaciones de higiene'
            ],
            'materiales_necesarios': ['Pasta profiláctica', 'Flúor', 'Hilo dental'],
            'instrumentos_necesarios': ['Ultrasonido', 'Copitas de profilaxis', 'Espejo bucal'],
            'cuidados_post': 'Evitar alimentos pigmentados por 2 horas',
            'publico': True
        },
        {
            'nombre': 'Resina Simple',
            'categoria': 'restauracion',
            'descripcion': 'Restauración con resina compuesta una superficie',
            'duracion_estimada': 45,
            'costo_base': 80000,
            'pasos_procedimiento': [
                'Anestesia local',
                'Aislamiento del campo operatorio',
                'Remoción de caries',
                'Preparación cavitaria',
                'Grabado ácido',
                'Aplicación de adhesivo',
                'Colocación de resina',
                'Fotocurado',
                'Pulido y ajuste oclusal'
            ],
            'materiales_necesarios': ['Resina compuesta', 'Ácido fosfórico', 'Adhesivo'],
            'instrumentos_necesarios': ['Lámpara de fotocurado', 'Fresas', 'Espátula'],
            'cuidados_post': 'Evitar alimentos duros por 24 horas',
            'publico': True
        },
        {
            'nombre': 'Endodoncia Unirradicular',
            'categoria': 'endodoncia',
            'descripcion': 'Tratamiento de conducto en diente unirradicular',
            'duracion_estimada': 90,
            'costo_base': 200000,
            'pasos_procedimiento': [
                'Anestesia profunda',
                'Acceso endodóntico',
                'Localización del conducto',
                'Instrumentación biomecánica',
                'Irrigación abundante',
                'Secado del conducto',
                'Obturación del conducto',
                'Restauración temporal'
            ],
            'materiales_necesarios': ['Limas endodónticas', 'Gutapercha', 'Cemento endodóntico'],
            'instrumentos_necesarios': ['Localizador apical', 'Motor endodóntico', 'Jeringa irrigación'],
            'cuidados_post': 'Restauración definitiva en 15 días',
            'publico': True
        }
    ]
    
    for plantilla_data in plantillas_basicas:
        plantilla = ProcedimientoTemplate(**plantilla_data)
        db.session.add(plantilla)
    
    try:
        db.session.commit()
        print("✅ Datos básicos inicializados correctamente")
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error al inicializar datos básicos: {str(e)}")

def mostrar_resumen_tablas():
    """Muestra un resumen de las tablas creadas"""
    print("\n📊 RESUMEN DE NUEVAS TABLAS CREADAS:")
    print("=" * 50)
    
    tablas_nuevas = [
        ('interaccion_paciente', 'Historial de interacciones con pacientes'),
        ('recordatorio', 'Sistema de recordatorios automáticos'),
        ('diente', 'Catálogo de dientes para odontograma'),
        ('estado_dental', 'Estados dentales (sano, caries, etc.)'),
        ('odontograma', 'Odontogramas digitales'),
        ('detalle_odontograma', 'Detalle de cada diente en odontograma'),
        ('plan_tratamiento', 'Planes de tratamiento con fases'),
        ('fase_tratamiento', 'Fases de los planes de tratamiento'),
        ('tratamiento_foto', 'Registro fotográfico de tratamientos'),
        ('alerta_medica', 'Alertas por condiciones médicas'),
        ('procedimiento_template', 'Plantillas de procedimientos'),
        ('cita_espera', 'Lista de espera para citas'),
        ('configuracion_reporte', 'Configuraciones de reportes personalizados'),
        ('metrica_financiera', 'Métricas financieras del consultorio'),
        ('integracion_calendario', 'Integración con calendarios externos')
    ]
    
    for tabla, descripcion in tablas_nuevas:
        print(f"• {tabla:<25} - {descripcion}")
    
    print("\n🎯 NUEVAS FUNCIONALIDADES DISPONIBLES:")
    print("=" * 50)
    funcionalidades = [
        "✅ Historial completo de interacciones con pacientes",
        "✅ Sistema de recordatorios automáticos",
        "✅ Odontograma digital interactivo",
        "✅ Planes de tratamiento con fases",
        "✅ Registro fotográfico integrado",
        "✅ Sistema de alertas médicas",
        "✅ Plantillas de procedimientos personalizables",
        "✅ Lista de espera para citas",
        "✅ Reportes personalizables",
        "✅ Dashboard financiero",
        "✅ Integración con calendarios externos"
    ]
    
    for funcionalidad in funcionalidades:
        print(funcionalidad)

if __name__ == '__main__':
    print("🏥 MIGRACIÓN DE FUNCIONALIDADES AVANZADAS")
    print("=" * 50)
    
    if crear_tablas_avanzadas():
        mostrar_resumen_tablas()
        print("\n🎉 ¡Migración completada exitosamente!")
        print("💡 Ahora puedes usar todas las nuevas funcionalidades avanzadas.")
    else:
        print("\n💥 Error en la migración. Revisa los logs para más detalles.")
        sys.exit(1)
