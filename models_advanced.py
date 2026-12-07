from db import db
from datetime import datetime, date
from sqlalchemy import JSON, Text
import json

class InteraccionPaciente(db.Model):
    """Historial completo de interacciones con pacientes"""
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # llamada, email, visita, whatsapp, sms
    direccion = db.Column(db.String(20))  # entrante, saliente
    asunto = db.Column(db.String(200))
    contenido = db.Column(db.Text)
    fecha_interaccion = db.Column(db.DateTime, default=datetime.utcnow)
    duracion = db.Column(db.Integer)  # En minutos para llamadas
    estado = db.Column(db.String(20), default='completada')  # completada, pendiente, fallida
    notas = db.Column(db.Text)
    archivo_adjunto = db.Column(db.String(500))
    
    # Relaciones
    paciente = db.relationship('Paciente', backref='interacciones')
    usuario = db.relationship('Usuario', backref='interacciones_realizadas')

class Recordatorio(db.Model):
    """Sistema de recordatorios automáticos"""
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    consulta_id = db.Column(db.Integer, db.ForeignKey('consulta.id'))
    tipo = db.Column(db.String(50), nullable=False)  # cita, tratamiento, medicamento, control
    metodo = db.Column(db.String(20), nullable=False)  # email, sms, whatsapp, llamada
    mensaje = db.Column(db.Text)
    fecha_programada = db.Column(db.DateTime, nullable=False)
    fecha_enviado = db.Column(db.DateTime)
    estado = db.Column(db.String(20), default='pendiente')  # pendiente, enviado, fallido, cancelado
    intentos = db.Column(db.Integer, default=0)
    respuesta_paciente = db.Column(db.String(20))  # confirmado, reagendado, cancelado
    notas = db.Column(db.Text)
    
    # Relaciones
    paciente = db.relationship('Paciente', backref='recordatorios')
    consulta = db.relationship('Consulta', backref='recordatorios')

class Diente(db.Model):
    """Catálogo de dientes para el odontograma"""
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.Integer, nullable=False)  # 1-32 para adultos, 51-85 para niños
    nombre = db.Column(db.String(50))  # Incisivo central, premolar, etc.
    cuadrante = db.Column(db.Integer)  # 1,2,3,4 para adultos; 5,6,7,8 para temporales
    tipo_denticion = db.Column(db.String(20), default='permanente')  # permanente, temporal
    posicion = db.Column(db.String(20))  # superior, inferior
    lado = db.Column(db.String(20))  # derecho, izquierdo

class EstadoDental(db.Model):
    """Estados posibles de cada diente"""
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(10), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(200))
    color_hex = db.Column(db.String(7))  # Color para mostrar en el odontograma
    icono = db.Column(db.String(50))  # Clase de icono o símbolo
    categoria = db.Column(db.String(50))  # caries, restauracion, endodoncia, etc.

class Odontograma(db.Model):
    """Odontograma digital del paciente"""
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    odontologo_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'), nullable=False)
    version = db.Column(db.Integer, default=1)
    activo = db.Column(db.Boolean, default=True)
    notas = db.Column(db.Text)
    
    # Relaciones
    paciente = db.relationship('Paciente', backref='odontogramas')
    odontologo = db.relationship('Odontologo', backref='odontogramas_creados')
    detalles = db.relationship('DetalleOdontograma', backref='odontograma', lazy=True, cascade='all, delete-orphan')

class DetalleOdontograma(db.Model):
    """Detalle de cada diente en el odontograma"""
    id = db.Column(db.Integer, primary_key=True)
    odontograma_id = db.Column(db.Integer, db.ForeignKey('odontograma.id'), nullable=False)
    diente_id = db.Column(db.Integer, db.ForeignKey('diente.id'), nullable=False)
    estado_dental_id = db.Column(db.Integer, db.ForeignKey('estado_dental.id'), nullable=False)
    caras_afectadas = db.Column(JSON)  # ['oclusal', 'mesial', 'distal', 'vestibular', 'lingual']
    observaciones = db.Column(db.String(500))
    fecha_tratamiento = db.Column(db.Date)
    costo_estimado = db.Column(db.Float)
    urgencia = db.Column(db.String(20), default='baja')  # alta, media, baja
    
    # Relaciones
    diente = db.relationship('Diente')
    estado_dental = db.relationship('EstadoDental')

class PlanTratamiento(db.Model):
    """Planes de tratamiento con fases"""
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    odontologo_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'), nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_inicio = db.Column(db.Date)
    fecha_fin_estimada = db.Column(db.Date)
    fecha_fin_real = db.Column(db.Date)
    estado = db.Column(db.String(30), default='planificado')  # planificado, en_progreso, completado, suspendido, cancelado
    costo_total_estimado = db.Column(db.Float)
    costo_total_real = db.Column(db.Float)
    porcentaje_completado = db.Column(db.Integer, default=0)
    prioridad = db.Column(db.String(20), default='media')  # alta, media, baja
    notas_generales = db.Column(db.Text)
    
    # Relaciones
    paciente = db.relationship('Paciente', backref='planes_tratamiento')
    odontologo = db.relationship('Odontologo', backref='planes_creados')
    fases = db.relationship('FaseTratamiento', backref='plan', lazy=True, cascade='all, delete-orphan')

class FaseTratamiento(db.Model):
    """Fases dentro de un plan de tratamiento"""
    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('plan_tratamiento.id'), nullable=False)
    numero_fase = db.Column(db.Integer, nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    procedimientos = db.Column(JSON)  # Lista de procedimientos
    fecha_inicio = db.Column(db.Date)
    fecha_fin = db.Column(db.Date)
    duracion_estimada = db.Column(db.Integer)  # En días
    costo_estimado = db.Column(db.Float)
    costo_real = db.Column(db.Float)
    estado = db.Column(db.String(30), default='pendiente')  # pendiente, en_progreso, completada, suspendida
    dependencias = db.Column(JSON)  # IDs de fases que deben completarse antes
    notas = db.Column(db.Text)

class TratamientoFoto(db.Model):
    """Registro fotográfico de tratamientos"""
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey('plan_tratamiento.id'))
    fase_id = db.Column(db.Integer, db.ForeignKey('fase_tratamiento.id'))
    consulta_id = db.Column(db.Integer, db.ForeignKey('consulta.id'))
    tipo = db.Column(db.String(50), nullable=False)  # antes, durante, despues, control, complicacion
    categoria = db.Column(db.String(50))  # intraoral, extraoral, radiografia, modelo
    zona_anatomica = db.Column(db.String(100))
    angulo_vista = db.Column(db.String(50))  # frontal, lateral, oclusal, etc.
    nombre_archivo = db.Column(db.String(200), nullable=False)
    ruta_archivo = db.Column(db.String(500), nullable=False)
    descripcion = db.Column(db.Text)
    fecha_toma = db.Column(db.DateTime, default=datetime.utcnow)
    odontologo_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'), nullable=False)
    calidad_imagen = db.Column(db.String(20), default='buena')
    visible_paciente = db.Column(db.Boolean, default=True)
    
    # Relaciones
    paciente = db.relationship('Paciente', backref='fotos_tratamiento')
    plan = db.relationship('PlanTratamiento', backref='fotos')
    fase = db.relationship('FaseTratamiento', backref='fotos')
    consulta = db.relationship('Consulta', backref='fotos')
    odontologo = db.relationship('Odontologo', backref='fotos_tomadas')

class AlertaMedica(db.Model):
    """Sistema de alertas por condiciones médicas especiales"""
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # alergia, enfermedad, medicamento, condicion_especial
    descripcion = db.Column(db.String(200), nullable=False)
    gravedad = db.Column(db.String(20), nullable=False)  # critica, alta, media, baja
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    activa = db.Column(db.Boolean, default=True)
    color_alerta = db.Column(db.String(7), default='#ff0000')  # Color para mostrar la alerta
    instrucciones = db.Column(db.Text)  # Qué hacer cuando aparezca esta alerta
    medicamentos_contraindicados = db.Column(JSON)
    procedimientos_contraindicados = db.Column(JSON)
    usuario_creador_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    
    # Relaciones
    paciente = db.relationship('Paciente', backref='alertas_medicas')
    usuario_creador = db.relationship('Usuario', backref='alertas_creadas')

class ProcedimientoTemplate(db.Model):
    """Plantillas de procedimientos personalizables"""
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.String(50))  # endodoncia, cirugia, restauracion, etc.
    descripcion = db.Column(db.Text)
    duracion_estimada = db.Column(db.Integer)  # En minutos
    costo_base = db.Column(db.Float)
    pasos_procedimiento = db.Column(JSON)  # Lista ordenada de pasos
    materiales_necesarios = db.Column(JSON)  # Lista de materiales
    instrumentos_necesarios = db.Column(JSON)  # Lista de instrumentos
    cuidados_post = db.Column(db.Text)
    contraindicaciones = db.Column(db.Text)
    notas_especiales = db.Column(db.Text)
    odontologo_creador_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'))
    publico = db.Column(db.Boolean, default=False)  # Si otros odontólogos pueden usar la plantilla
    activo = db.Column(db.Boolean, default=True)
    
    # Relación
    odontologo_creador = db.relationship('Odontologo', backref='plantillas_creadas')

class CitaEspera(db.Model):
    """Lista de espera para citas canceladas"""
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    odontologo_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'))
    consultorio_id = db.Column(db.Integer, db.ForeignKey('consultorio.id'))
    tipo_consulta = db.Column(db.String(50))
    fecha_preferida_inicio = db.Column(db.Date)
    fecha_preferida_fin = db.Column(db.Date)
    horario_preferencia = db.Column(JSON)  # {'manana': True, 'tarde': False, 'horas': ['09:00', '10:00']}
    prioridad = db.Column(db.String(20), default='normal')  # urgente, alta, normal, baja
    motivo = db.Column(db.String(200))
    contacto_preferido = db.Column(db.String(20), default='telefono')  # telefono, email, whatsapp
    fecha_solicitud = db.Column(db.DateTime, default=datetime.utcnow)
    estado = db.Column(db.String(20), default='activa')  # activa, asignada, cancelada, expirada
    notas = db.Column(db.Text)
    
    # Relaciones
    paciente = db.relationship('Paciente', backref='lista_espera')
    odontologo = db.relationship('Odontologo', backref='lista_espera_consultas')
    consultorio = db.relationship('Consultorio', backref='lista_espera_citas')

class ConfiguracionReporte(db.Model):
    """Configuraciones para reportes personalizables"""
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    tipo_reporte = db.Column(db.String(50), nullable=False)  # pacientes, consultas, financiero, tratamientos
    configuracion_json = db.Column(JSON)  # Filtros, campos, agrupaciones, etc.
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    publico = db.Column(db.Boolean, default=False)
    favorito = db.Column(db.Boolean, default=False)
    
    # Relación
    usuario = db.relationship('Usuario', backref='configuraciones_reporte')

class MetricaFinanciera(db.Model):
    """Métricas financieras del consultorio"""
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.Date, nullable=False)
    consultorio_id = db.Column(db.Integer, db.ForeignKey('consultorio.id'))
    ingresos_consultas = db.Column(db.Float, default=0)
    ingresos_cirugias = db.Column(db.Float, default=0)
    ingresos_tratamientos = db.Column(db.Float, default=0)
    gastos_operacionales = db.Column(db.Float, default=0)
    gastos_materiales = db.Column(db.Float, default=0)
    numero_consultas = db.Column(db.Integer, default=0)
    numero_pacientes_nuevos = db.Column(db.Integer, default=0)
    numero_tratamientos_completados = db.Column(db.Integer, default=0)
    tiempo_promedio_consulta = db.Column(db.Integer)  # En minutos
    indice_satisfaccion = db.Column(db.Float)  # Del 1 al 5
    notas = db.Column(db.Text)
    
    # Relación
    consultorio = db.relationship('Consultorio', backref='metricas_financieras')

class IntegracionCalendario(db.Model):
    """Integración con calendarios externos"""
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    tipo_calendario = db.Column(db.String(30), nullable=False)  # google, outlook, apple, other
    calendar_id_externo = db.Column(db.String(200))
    token_acceso = db.Column(db.Text)  # Token encriptado
    token_refresh = db.Column(db.Text)  # Token refresh encriptado
    fecha_expiracion = db.Column(db.DateTime)
    activo = db.Column(db.Boolean, default=True)
    sincronizacion_automatica = db.Column(db.Boolean, default=True)
    ultima_sincronizacion = db.Column(db.DateTime)
    configuracion = db.Column(JSON)  # Configuraciones específicas del calendario
    
    # Relación
    usuario = db.relationship('Usuario', backref='integraciones_calendario')

# Función para inicializar datos básicos
def init_advanced_data():
    """Inicializar datos básicos para las funcionalidades avanzadas"""
    
    # Estados dentales básicos
    estados_basicos = [
        {'codigo': 'SANO', 'nombre': 'Sano', 'descripcion': 'Diente sano', 'color_hex': '#90EE90', 'categoria': 'normal'},
        {'codigo': 'CARIES', 'nombre': 'Caries', 'descripcion': 'Caries dental', 'color_hex': '#8B4513', 'categoria': 'patologia'},
        {'codigo': 'OBTUR', 'nombre': 'Obturado', 'descripcion': 'Diente obturado', 'color_hex': '#C0C0C0', 'categoria': 'restauracion'},
        {'codigo': 'CORONA', 'nombre': 'Corona', 'descripcion': 'Corona dental', 'color_hex': '#FFD700', 'categoria': 'protesis'},
        {'codigo': 'ENDOD', 'nombre': 'Endodoncia', 'descripcion': 'Tratamiento endodóntico', 'color_hex': '#FF6347', 'categoria': 'endodoncia'},
        {'codigo': 'EXTRAC', 'nombre': 'Extraído', 'descripcion': 'Diente extraído', 'color_hex': '#FF0000', 'categoria': 'cirugia'},
        {'codigo': 'IMPLANT', 'nombre': 'Implante', 'descripcion': 'Implante dental', 'color_hex': '#4682B4', 'categoria': 'implantologia'},
        {'codigo': 'AUSENT', 'nombre': 'Ausente', 'descripcion': 'Diente ausente congénitamente', 'color_hex': '#FFFF00', 'categoria': 'anomalia'}
    ]
    
    # Dientes permanentes (1-32)
    dientes_permanentes = [
        # Cuadrante 1 (Superior derecho)
        {'numero': 18, 'nombre': 'Tercer molar superior derecho', 'cuadrante': 1, 'posicion': 'superior', 'lado': 'derecho'},
        {'numero': 17, 'nombre': 'Segundo molar superior derecho', 'cuadrante': 1, 'posicion': 'superior', 'lado': 'derecho'},
        {'numero': 16, 'nombre': 'Primer molar superior derecho', 'cuadrante': 1, 'posicion': 'superior', 'lado': 'derecho'},
        {'numero': 15, 'nombre': 'Segundo premolar superior derecho', 'cuadrante': 1, 'posicion': 'superior', 'lado': 'derecho'},
        {'numero': 14, 'nombre': 'Primer premolar superior derecho', 'cuadrante': 1, 'posicion': 'superior', 'lado': 'derecho'},
        {'numero': 13, 'nombre': 'Canino superior derecho', 'cuadrante': 1, 'posicion': 'superior', 'lado': 'derecho'},
        {'numero': 12, 'nombre': 'Incisivo lateral superior derecho', 'cuadrante': 1, 'posicion': 'superior', 'lado': 'derecho'},
        {'numero': 11, 'nombre': 'Incisivo central superior derecho', 'cuadrante': 1, 'posicion': 'superior', 'lado': 'derecho'},
        # Cuadrante 2 (Superior izquierdo)
        {'numero': 21, 'nombre': 'Incisivo central superior izquierdo', 'cuadrante': 2, 'posicion': 'superior', 'lado': 'izquierdo'},
        {'numero': 22, 'nombre': 'Incisivo lateral superior izquierdo', 'cuadrante': 2, 'posicion': 'superior', 'lado': 'izquierdo'},
        {'numero': 23, 'nombre': 'Canino superior izquierdo', 'cuadrante': 2, 'posicion': 'superior', 'lado': 'izquierdo'},
        {'numero': 24, 'nombre': 'Primer premolar superior izquierdo', 'cuadrante': 2, 'posicion': 'superior', 'lado': 'izquierdo'},
        {'numero': 25, 'nombre': 'Segundo premolar superior izquierdo', 'cuadrante': 2, 'posicion': 'superior', 'lado': 'izquierdo'},
        {'numero': 26, 'nombre': 'Primer molar superior izquierdo', 'cuadrante': 2, 'posicion': 'superior', 'lado': 'izquierdo'},
        {'numero': 27, 'nombre': 'Segundo molar superior izquierdo', 'cuadrante': 2, 'posicion': 'superior', 'lado': 'izquierdo'},
        {'numero': 28, 'nombre': 'Tercer molar superior izquierdo', 'cuadrante': 2, 'posicion': 'superior', 'lado': 'izquierdo'},
        # Cuadrante 3 (Inferior izquierdo)
        {'numero': 38, 'nombre': 'Tercer molar inferior izquierdo', 'cuadrante': 3, 'posicion': 'inferior', 'lado': 'izquierdo'},
        {'numero': 37, 'nombre': 'Segundo molar inferior izquierdo', 'cuadrante': 3, 'posicion': 'inferior', 'lado': 'izquierdo'},
        {'numero': 36, 'nombre': 'Primer molar inferior izquierdo', 'cuadrante': 3, 'posicion': 'inferior', 'lado': 'izquierdo'},
        {'numero': 35, 'nombre': 'Segundo premolar inferior izquierdo', 'cuadrante': 3, 'posicion': 'inferior', 'lado': 'izquierdo'},
        {'numero': 34, 'nombre': 'Primer premolar inferior izquierdo', 'cuadrante': 3, 'posicion': 'inferior', 'lado': 'izquierdo'},
        {'numero': 33, 'nombre': 'Canino inferior izquierdo', 'cuadrante': 3, 'posicion': 'inferior', 'lado': 'izquierdo'},
        {'numero': 32, 'nombre': 'Incisivo lateral inferior izquierdo', 'cuadrante': 3, 'posicion': 'inferior', 'lado': 'izquierdo'},
        {'numero': 31, 'nombre': 'Incisivo central inferior izquierdo', 'cuadrante': 3, 'posicion': 'inferior', 'lado': 'izquierdo'},
        # Cuadrante 4 (Inferior derecho)
        {'numero': 41, 'nombre': 'Incisivo central inferior derecho', 'cuadrante': 4, 'posicion': 'inferior', 'lado': 'derecho'},
        {'numero': 42, 'nombre': 'Incisivo lateral inferior derecho', 'cuadrante': 4, 'posicion': 'inferior', 'lado': 'derecho'},
        {'numero': 43, 'nombre': 'Canino inferior derecho', 'cuadrante': 4, 'posicion': 'inferior', 'lado': 'derecho'},
        {'numero': 44, 'nombre': 'Primer premolar inferior derecho', 'cuadrante': 4, 'posicion': 'inferior', 'lado': 'derecho'},
        {'numero': 45, 'nombre': 'Segundo premolar inferior derecho', 'cuadrante': 4, 'posicion': 'inferior', 'lado': 'derecho'},
        {'numero': 46, 'nombre': 'Primer molar inferior derecho', 'cuadrante': 4, 'posicion': 'inferior', 'lado': 'derecho'},
        {'numero': 47, 'nombre': 'Segundo molar inferior derecho', 'cuadrante': 4, 'posicion': 'inferior', 'lado': 'derecho'},
        {'numero': 48, 'nombre': 'Tercer molar inferior derecho', 'cuadrante': 4, 'posicion': 'inferior', 'lado': 'derecho'},
    ]
    
    return estados_basicos, dientes_permanentes
