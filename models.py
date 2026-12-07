from db import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False)  # 'admin' o 'odontologo'
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Consultorio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    direccion = db.Column(db.String(200), nullable=False)
    telefono = db.Column(db.String(20))
    email = db.Column(db.String(120))
    horario_atencion = db.Column(db.String(100))
    especialidades = db.Column(db.Text)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    odontologos = db.relationship('Odontologo', backref='consultorio', lazy=True)
    consultas = db.relationship('Consulta', backref='consultorio', lazy=True)
    
    def __repr__(self):
        return f'<Consultorio {self.nombre}>'

class Odontologo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombres = db.Column(db.String(100), nullable=False)
    apellidos = db.Column(db.String(100), nullable=False)
    numero_colegiatura = db.Column(db.String(50), unique=True, nullable=False)
    especialidad = db.Column(db.String(100))
    telefono = db.Column(db.String(20))
    email = db.Column(db.String(120))
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    años_experiencia = db.Column(db.Integer)
    consultorio_id = db.Column(db.Integer, db.ForeignKey('consultorio.id'))
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'))
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    usuario = db.relationship('Usuario', backref='odontologo_profile')
    consultas = db.relationship('Consulta', backref='odontologo', lazy=True)
    
    @property
    def nombre_completo(self):
        return f'Dr. {self.nombres} {self.apellidos}'
    
    def __repr__(self):
        return f'<Odontologo {self.nombre_completo}>'

class Paciente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    fecha_nacimiento = db.Column(db.Date, nullable=False)
    cedula = db.Column(db.String(20), unique=True)
    telefono = db.Column(db.String(20))
    email = db.Column(db.String(120))
    direccion = db.Column(db.String(200))
    ocupacion = db.Column(db.String(100))
    estado_civil = db.Column(db.String(20))
    contacto_emergencia = db.Column(db.String(100))
    telefono_emergencia = db.Column(db.String(20))
    alergias = db.Column(db.Text)
    medicamentos_actuales = db.Column(db.Text)
    enfermedades_sistemicas = db.Column(db.Text)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    historias = db.relationship('HistoriaClinica', backref='paciente', lazy=True, cascade='all, delete-orphan')
    consultas = db.relationship('Consulta', backref='paciente', lazy=True)
    cirugias = db.relationship('Cirugia', backref='paciente', lazy=True)
    ortodoncias = db.relationship('Ortodoncia', backref='paciente', lazy=True)

    @property
    def nombre_completo(self):
        return f'{self.nombre} {self.apellido}'
    
    @property
    def edad(self):
        from datetime import date
        today = date.today()
        return today.year - self.fecha_nacimiento.year - ((today.month, today.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day))

    def __repr__(self):
        return f'<Paciente {self.nombre_completo}>'

class HistoriaClinica(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    odontologo_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'), nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    motivo_consulta = db.Column(db.Text)
    antecedentes_personales = db.Column(db.Text)
    antecedentes_familiares = db.Column(db.Text)
    examen_clinico = db.Column(db.Text)
    diagnostico_principal = db.Column(db.Text)
    diagnosticos_secundarios = db.Column(db.Text)
    plan_tratamiento = db.Column(db.Text)
    observaciones_generales = db.Column(db.Text)
    estado = db.Column(db.String(20), default='activo')  # activo, cerrado, suspendido
    
    # Relaciones
    odontologo = db.relationship('Odontologo', backref='historias_clinicas')
    examenes = db.relationship('Examen', backref='historia', lazy=True, cascade='all, delete-orphan')
    radiografias = db.relationship('Radiografia', backref='historia', lazy=True, cascade='all, delete-orphan')
    observaciones = db.relationship('ObservacionClinica', backref='historia', lazy=True, cascade='all, delete-orphan')

class ObservacionClinica(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    historia_id = db.Column(db.Integer, db.ForeignKey('historia_clinica.id'), nullable=False)
    odontologo_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'), nullable=True)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    tipo = db.Column(db.String(50))  # consulta, seguimiento, emergencia, control
    observacion = db.Column(db.Text, nullable=False)
    tratamiento_realizado = db.Column(db.Text)
    recomendaciones = db.Column(db.Text)
    proxima_cita = db.Column(db.Date)
    
    # Relación
    odontologo = db.relationship('Odontologo', backref='observaciones_realizadas')

class Consulta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    odontologo_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'))
    consultorio_id = db.Column(db.Integer, db.ForeignKey('consultorio.id'))
    fecha = db.Column(db.DateTime, nullable=False)
    motivo = db.Column(db.String(200))
    diagnostico = db.Column(db.Text)
    tratamiento = db.Column(db.Text)
    observaciones = db.Column(db.Text)
    estado = db.Column(db.String(20), default='programada')  # programada, realizada, cancelada
    costo = db.Column(db.Float)
    tipo_consulta = db.Column(db.String(50))  # inicial, control, emergencia, seguimiento

class Cirugia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False)
    tipo = db.Column(db.String(100))
    descripcion = db.Column(db.Text)
    duracion = db.Column(db.Integer)  # En minutos
    costo = db.Column(db.Float)

class Ortodoncia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    fecha_inicio = db.Column(db.Date, nullable=False)
    fecha_fin = db.Column(db.Date)
    tipo_aparato = db.Column(db.String(100))
    descripcion = db.Column(db.Text)
    activo = db.Column(db.Boolean, default=True)

class Examen(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    historia_id = db.Column(db.Integer, db.ForeignKey('historia_clinica.id'), nullable=False)
    odontologo_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'), nullable=False)
    tipo = db.Column(db.String(100))  # periapical, panoramica, bite-wing, oclusal, etc.
    fecha = db.Column(db.Date, nullable=False)
    resultado = db.Column(db.Text)
    interpretacion = db.Column(db.Text)
    recomendaciones = db.Column(db.Text)
    
    # Relación
    odontologo = db.relationship('Odontologo', backref='examenes_realizados')

class Radiografia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    historia_id = db.Column(db.Integer, db.ForeignKey('historia_clinica.id'), nullable=False)
    odontologo_id = db.Column(db.Integer, db.ForeignKey('odontologo.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    tipo_radiografia = db.Column(db.String(50))  # periapical, panoramica, bite-wing, oclusal
    zona_anatomica = db.Column(db.String(100))  # maxilar, mandibular, sector anterior, etc.
    nombre_archivo = db.Column(db.String(200))
    ruta_archivo = db.Column(db.String(500))
    descripcion = db.Column(db.Text)
    observaciones_radiologicas = db.Column(db.Text)
    hallazgos_patologicos = db.Column(db.Text)
    calidad_imagen = db.Column(db.String(20), default='buena')  # excelente, buena, regular, mala
    
    # Relación
    odontologo = db.relationship('Odontologo', backref='radiografias_tomadas')
    
    @property
    def extension_archivo(self):
        if self.nombre_archivo:
            return self.nombre_archivo.split('.')[-1].lower()
        return None
    
    @property
    def es_imagen_valida(self):
        extensiones_validas = ['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'dcm']
        return self.extension_archivo in extensiones_validas if self.extension_archivo else False
