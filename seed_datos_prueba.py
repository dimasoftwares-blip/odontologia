"""
Genera odontologia.db (SQLite) con datos de prueba para despliegue en Render.

Uso:
    DATABASE_URL=sqlite:///odontologia.db python seed_datos_prueba.py

El archivo odontologia.db queda en la raiz del proyecto y puede subirse a Git.
"""
import os
import sys
from datetime import datetime, date, timedelta

# Forzar SQLite antes de importar app
os.environ['DATABASE_URL'] = os.environ.get('DATABASE_URL', 'sqlite:///odontologia.db')

from app import app, db
from models import (Usuario, Paciente, Consulta, Cirugia, Ortodoncia,
                    HistoriaClinica, Examen, Radiografia, Consultorio,
                    Odontologo, ObservacionClinica)


def seed():
    with app.app_context():
        db.create_all()

        # ---- Usuarios ----
        admin = Usuario.query.filter_by(username='admin').first()
        if not admin:
            admin = Usuario(username='admin', rol='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.flush()

        doctor_user = Usuario.query.filter_by(username='doctor').first()
        if not doctor_user:
            doctor_user = Usuario(username='doctor', rol='odontologo')
            doctor_user.set_password('doctor123')
            db.session.add(doctor_user)
            db.session.flush()

        # ---- Consultorio ----
        consultorio = Consultorio.query.first()
        if not consultorio:
            consultorio = Consultorio(
                nombre='Clínica Dental Sonrisa',
                direccion='Av. Principal, Edif. Centro, Piso 2',
                telefono='0212-555-0100',
                email='contacto@sonrisa.com',
                horario_atencion='Lun-Vie 8:00-18:00',
                especialidades='Odontología general, Ortodoncia, Cirugía'
            )
            db.session.add(consultorio)
            db.session.flush()

        # ---- Odontólogo ----
        odontologo = Odontologo.query.first()
        if not odontologo:
            odontologo = Odontologo(
                nombres='Juan Carlos',
                apellidos='Pérez González',
                numero_colegiatura='FC-12345',
                especialidad='Odontología General',
                telefono='0414-555-0101',
                email='jperez@sonrisa.com',
                años_experiencia=12,
                consultorio_id=consultorio.id,
                usuario_id=doctor_user.id
            )
            db.session.add(odontologo)
            db.session.flush()

        # ---- Pacientes ----
        datos_pacientes = [
            ('María', 'Fernández', '1990-03-15', 'V-12345678', '0414-111-2233',
             'maria.f@email.com', 'Ninguna', 'Ninguno', 'Ninguna'),
            ('José', 'Rodríguez', '1985-07-22', 'V-23456789', '0424-222-3344',
             'jose.r@email.com', 'Penicilina', 'Losartán 50mg', 'Hipertensión'),
            ('Ana', 'Martínez', '1995-11-08', 'V-34567890', '0412-333-4455',
             'ana.m@email.com', 'Ninguna', 'Ninguno', 'Ninguna'),
            ('Carlos', 'López', '1978-01-30', 'V-45678901', '0416-444-5566',
             'carlos.l@email.com', 'Aspirina', 'Metformina', 'Diabetes tipo 2'),
            ('Lucía', 'García', '2000-05-12', 'V-56789012', '0426-555-6677',
             'lucia.g@email.com', 'Ninguna', 'Anticonceptivos orales', 'Ninguna'),
            ('Pedro', 'Hernández', '1968-09-25', 'V-67890123', '0414-666-7788',
             'pedro.h@email.com', 'Sulfas', 'Ninguno', 'Asma'),
        ]

        pacientes = []
        for nombre, apellido, fnac, cedula, tel, email, alerg, meds, enfr in datos_pacientes:
            p = Paciente.query.filter_by(cedula=cedula).first()
            if not p:
                p = Paciente(
                    nombre=nombre, apellido=apellido,
                    fecha_nacimiento=date.fromisoformat(fnac),
                    cedula=cedula, telefono=tel, email=email,
                    direccion='Caracas', estado_civil='Soltero(a)',
                    alergias=alerg, medicamentos_actuales=meds,
                    enfermedades_sistemicas=enfr
                )
                db.session.add(p)
                db.session.flush()
            pacientes.append(p)

        # ---- Historias Clínicas ----
        motivos = [
            'Dolor en pieza 36 (molar inferior izquierdo)',
            'Control de rutina y limpieza dental',
            'Sensibilidad al frío en dientes anteriores',
            'Extracción de tercer molar (cordal)',
            'Apiñamiento dental - evaluación ortodoncia',
            'Control post operatorio'
        ]
        diagnosticos = [
            'Caries dental en pieza 36',
            'Sin patologías - paciente sano',
            'Caries incipiente en piezas 11 y 21',
            'Cordal semiimpactado con pericoronitis',
            'Apiñamiento moderado en sector anterior',
            'Evolución favorable post exodoncia'
        ]
        planes = [
            'Restauración con resina compuesta en pieza 36',
            'Profilaxis y aplicación de flúor',
            'Restauraciones en piezas 11 y 21, control en 2 semanas',
            'Exodoncia quirúrgica del cordal',
            'Evaluación para tratamiento de ortodoncia fija',
            'Retiro de suturas y control'
        ]

        historias = []
        for i, p in enumerate(pacientes):
            h = HistoriaClinica.query.filter_by(paciente_id=p.id).first()
            if not h:
                h = HistoriaClinica(
                    paciente_id=p.id,
                    odontologo_id=odontologo.id,
                    fecha_creacion=datetime.utcnow() - timedelta(days=30 - i * 4),
                    motivo_consulta=motivos[i],
                    antecedentes_personales='Ninguno relevante' if i % 2 == 0 else 'Refiere ansiedad dental',
                    antecedentes_familiares='Sin antecedentes odontológicos familiares',
                    examen_clinico='Examen clínico completo sin hallazgos adicionales',
                    diagnostico_principal=diagnosticos[i],
                    diagnosticos_secundarios='Ninguno',
                    plan_tratamiento=planes[i],
                    observaciones_generales='Paciente colaborador',
                    estado='activo'
                )
                db.session.add(h)
                db.session.flush()
            historias.append(h)

        # ---- Observaciones ----
        if not ObservacionClinica.query.first():
            obs = [
                (historias[0], 'control', 'Paciente refiere mejoría del dolor. Se realiza obturación temporal.',
                 'Restauración definitiva con resina', 'Evitar alimentos duros por 24h',
                 date.today() + timedelta(days=14)),
                (historias[2], 'seguimiento', 'Sensibilidad disminuida. Se agenda control.',
                 'Aplicación de sellador', 'Usar pasta desensibilizante',
                 date.today() + timedelta(days=21)),
            ]
            for h, tipo, texto, trat, rec, prox in obs:
                db.session.add(ObservacionClinica(
                    historia_id=h.id, odontologo_id=odontologo.id,
                    tipo=tipo, observacion=texto,
                    tratamiento_realizado=trat, recomendaciones=rec,
                    proxima_cita=prox))

        # ---- Consultas ----
        if not Consulta.query.first():
            tipos = ['inicial', 'control', 'seguimiento', 'emergencia']
            estados = ['realizada', 'realizada', 'programada', 'programada', 'cancelada']
            for i in range(10):
                p = pacientes[i % len(pacientes)]
                h = historias[i % len(historias)]
                db.session.add(Consulta(
                    paciente_id=p.id, odontologo_id=odontologo.id,
                    consultorio_id=consultorio.id,
                    fecha=datetime.utcnow() + timedelta(days=i - 5),
                    motivo=f'Consulta {tipos[i % 4]} - paciente {p.nombre_completo}',
                    diagnostico='Ver historia clínica',
                    tratamiento='Según plan de tratamiento',
                    observaciones='Sin complicaciones',
                    estado=estados[i % len(estados)],
                    costo=25.0 + (i * 5),
                    tipo_consulta=tipos[i % 4]
                ))

        # ---- Exámenes ----
        if not Examen.query.first():
            for i, h in enumerate(historias[:4]):
                db.session.add(Examen(
                    historia_id=h.id, odontologo_id=odontologo.id,
                    tipo=['periapical', 'panoramica', 'bite-wing', 'oclusal'][i],
                    fecha=date.today() - timedelta(days=i),
                    resultado='Sin hallazgos patológicos' if i else 'Lesión cariosa en pieza 36',
                    interpretacion='Radiografía dentro de parámetros normales' if i else 'Caries que compromete esmalte y dentina',
                    recomendaciones='Controles periódicos' if i else 'Restauración indicada'
                ))

        # ---- Cirugía y Ortodoncia ----
        if not Cirugia.query.first():
            db.session.add(Cirugia(
                paciente_id=pacientes[3].id,
                fecha=datetime.utcnow() - timedelta(days=10),
                tipo='Exodoncia',
                descripcion='Exodoncia de tercer molar inferior derecho',
                duracion=45, costo=150.0))

        if not Ortodoncia.query.first():
            db.session.add(Ortodoncia(
                paciente_id=pacientes[4].id,
                fecha_inicio=date.today() - timedelta(days=60),
                tipo_aparato='Ortodoncia fija metálica',
                descripcion='Aparatología fija en ambas arcadas',
                activo=True))

        db.session.commit()
        print('✅ Base de datos SQLite con datos de prueba creada:',
              app.config['SQLALCHEMY_DATABASE_URI'])


if __name__ == '__main__':
    seed()
