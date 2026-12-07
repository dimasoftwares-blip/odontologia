from flask import Flask, render_template, redirect, url_for, session, request, flash, jsonify
from db import db
import secrets
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(16))  # Para sesiones seguras


def _resolver_database_uri():
    """Prioridad: DATABASE_URL > MySQL local disponible > SQLite local."""
    url = os.environ.get('DATABASE_URL')
    if url:
        return url
    mysql_url = 'mysql://root:TURING@localhost/odontologia'
    try:
        import pymysql
        conn = pymysql.connect(host='localhost', user='root', password='TURING',
                               database='odontologia', connect_timeout=3)
        conn.close()
        return mysql_url
    except Exception:
        return None


_db_uri = _resolver_database_uri()
if _db_uri is None:
    os.makedirs(app.instance_path, exist_ok=True)
    _sqlite_path = os.path.join(app.instance_path, 'odontologia.db').replace('\\', '/')
    _db_uri = 'sqlite:///' + _sqlite_path
    print('⚠️  MySQL no disponible; usando SQLite en', _sqlite_path)

app.config['SQLALCHEMY_DATABASE_URI'] = _db_uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)


# Healthcheck ligero para el loader estático (sin BD ni autenticación)
@app.route('/ping', methods=['GET', 'HEAD'])
def ping():
    response = jsonify({"status": "ok"})
    response.headers['Access-Control-Allow-Origin'] = '*'
    return response

# IMPORTAR MODELOS
from models import (Usuario, Paciente, Consulta, Cirugia, Ortodoncia, 
                   HistoriaClinica, Examen, Radiografia, Consultorio, 
                   Odontologo, ObservacionClinica)

# IMPORTAR MODELOS AVANZADOS
try:
    from models_advanced import (InteraccionPaciente, Recordatorio, Diente, EstadoDental, 
                                Odontograma, DetalleOdontograma, PlanTratamiento, FaseTratamiento,
                                TratamientoFoto, AlertaMedica, ProcedimientoTemplate, CitaEspera,
                                ConfiguracionReporte, MetricaFinanciera, IntegracionCalendario)
except ImportError:
    print("⚠️  Modelos avanzados no disponibles")
from datetime import datetime, date

# RUTAS BASICAS
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    return redirect(url_for('dashboard'))


# Autenticación y dashboard
from auth import bp as auth_bp
app.register_blueprint(auth_bp)

# Registrar rutas avanzadas
try:
    from routes_advanced import register_advanced_routes
    register_advanced_routes(app)
except ImportError:
    print("⚠️  Rutas avanzadas no disponibles")

# Función para inicializar la base de datos
def create_tables():
    with app.app_context():
        db.create_all()

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    try:
        from sqlalchemy import func
        from datetime import date, datetime, timedelta
        
        # Estadísticas básicas
        pacientes = Paciente.query.count()
        consultas = Consulta.query.count()
        cirugias = Cirugia.query.count()
        ortodoncias = Ortodoncia.query.count()
        
        # Nuevas estadísticas
        historias_clinicas = HistoriaClinica.query.count()
        historias_activas = HistoriaClinica.query.filter_by(estado='activo').count()
        radiografias = Radiografia.query.count()
        
        # Estadísticas temporales
        hoy = date.today()
        inicio_mes = date(hoy.year, hoy.month, 1)
        
        consultas_hoy = Consulta.query.filter(func.date(Consulta.fecha) == hoy).count()
        radiografias_mes = Radiografia.query.filter(Radiografia.fecha >= inicio_mes).count()
        
        # Consultas recientes (últimas 5)
        consultas_recientes = Consulta.query.join(Paciente).order_by(Consulta.fecha.desc()).limit(5).all()
        
        # Usuario actual
        rol = session.get('rol', '')
        usuario = db.session.get(Usuario, session['user_id'])
        
        return render_template('dashboard.html', 
                             pacientes=pacientes, 
                             consultas=consultas, 
                             cirugias=cirugias, 
                             ortodoncias=ortodoncias,
                             historias_clinicas=historias_clinicas,
                             historias_activas=historias_activas,
                             radiografias=radiografias,
                             consultas_hoy=consultas_hoy,
                             radiografias_mes=radiografias_mes,
                             consultas_recientes=consultas_recientes,
                             rol=rol, 
                             usuario=usuario)
    except Exception as e:
        flash('Error al cargar el dashboard', 'error')
        return redirect(url_for('auth.login'))

# RUTAS CRUD PARA PACIENTES
@app.route('/pacientes')
def listar_pacientes():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    try:
        pacientes = Paciente.query.all()
        return render_template('pacientes/listar.html', pacientes=pacientes)
    except Exception as e:
        flash('Error al cargar pacientes', 'error')
        return redirect(url_for('dashboard'))

@app.route('/pacientes/nuevo', methods=['GET', 'POST'])
def nuevo_paciente():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        try:
            paciente = Paciente(
                nombre=request.form['nombre'],
                apellido=request.form['apellido'],
                fecha_nacimiento=datetime.strptime(request.form['fecha_nacimiento'], '%Y-%m-%d').date(),
                cedula=request.form.get('cedula'),
                telefono=request.form.get('telefono'),
                email=request.form.get('email'),
                direccion=request.form.get('direccion'),
                ocupacion=request.form.get('ocupacion'),
                estado_civil=request.form.get('estado_civil'),
                contacto_emergencia=request.form.get('contacto_emergencia'),
                telefono_emergencia=request.form.get('telefono_emergencia'),
                alergias=request.form.get('alergias'),
                medicamentos_actuales=request.form.get('medicamentos_actuales'),
                enfermedades_sistemicas=request.form.get('enfermedades_sistemicas')
            )
            db.session.add(paciente)
            db.session.commit()
            flash('Paciente registrado exitosamente', 'success')
            return redirect(url_for('listar_pacientes'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al registrar paciente: {str(e)}', 'error')
            return render_template('pacientes/nuevo_mejorado.html')
    
    return render_template('pacientes/nuevo_mejorado.html')

@app.route('/pacientes/<int:id>/editar', methods=['GET', 'POST'])
def editar_paciente(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    paciente = Paciente.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            paciente.nombre = request.form['nombre']
            paciente.apellido = request.form['apellido']
            paciente.fecha_nacimiento = datetime.strptime(request.form['fecha_nacimiento'], '%Y-%m-%d').date()
            paciente.telefono = request.form.get('telefono')
            paciente.email = request.form.get('email')
            paciente.direccion = request.form.get('direccion')
            db.session.commit()
            flash('Paciente actualizado exitosamente', 'success')
            return redirect(url_for('listar_pacientes'))
        except Exception as e:
            db.session.rollback()
            flash('Error al actualizar paciente', 'error')
    
    return render_template('pacientes/editar.html', paciente=paciente)

@app.route('/pacientes/<int:id>/eliminar', methods=['POST'])
def eliminar_paciente(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    try:
        paciente = Paciente.query.get_or_404(id)
        db.session.delete(paciente)
        db.session.commit()
        flash('Paciente eliminado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar paciente', 'error')
    
    return redirect(url_for('listar_pacientes'))

@app.route('/pacientes/<int:id>/detalle')
def detalle_paciente(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    paciente = Paciente.query.get_or_404(id)
    historias = HistoriaClinica.query.filter_by(paciente_id=id).all()
    consultas = Consulta.query.filter_by(paciente_id=id).order_by(Consulta.fecha.desc()).all()
    cirugias = Cirugia.query.filter_by(paciente_id=id).order_by(Cirugia.fecha.desc()).all()
    ortodoncias = Ortodoncia.query.filter_by(paciente_id=id).all()
    
    return render_template('pacientes/detalle.html', 
                         paciente=paciente,
                         historias=historias,
                         consultas=consultas,
                         cirugias=cirugias,
                         ortodoncias=ortodoncias)

# RUTAS PARA CONSULTAS
@app.route('/consultas')
def listar_consultas():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    consultas = Consulta.query.join(Paciente).order_by(Consulta.fecha.desc()).all()
    return render_template('consultas/listar.html', consultas=consultas)

@app.route('/consultas/nueva', methods=['GET', 'POST'])
def nueva_consulta():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        try:
            consulta = Consulta(
                paciente_id=request.form['paciente_id'],
                fecha=datetime.strptime(request.form['fecha'], '%Y-%m-%dT%H:%M'),
                motivo=request.form.get('motivo'),
                observaciones=request.form.get('observaciones'),
                odontologo_id=request.form.get('odontologo_id') if request.form.get('odontologo_id') else None,
                consultorio_id=request.form.get('consultorio_id') if request.form.get('consultorio_id') else None,
                tipo_consulta=request.form.get('tipo_consulta'),
                estado=request.form.get('estado', 'programada'),
                costo=float(request.form.get('costo')) if request.form.get('costo') else None
            )
            db.session.add(consulta)
            db.session.commit()
            flash('Consulta programada exitosamente', 'success')
            return redirect(url_for('listar_consultas'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al programar consulta: {str(e)}', 'error')
    
    # Obtener datos para el formulario
    pacientes = Paciente.query.filter_by(activo=True).all()
    odontologos = Odontologo.query.filter_by(activo=True).all()
    consultorios = Consultorio.query.filter_by(activo=True).all()
    
    return render_template('consultas/nueva.html', 
                         pacientes=pacientes, 
                         odontologos=odontologos,
                         consultorios=consultorios)

# Reportes
@app.route('/reporte/<string:tipo>')
def reporte(tipo):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    try:
        if tipo == 'pacientes':
            datos = Paciente.query.all()
            titulo = 'Reporte de Pacientes'
        elif tipo == 'consultas':
            datos = Consulta.query.join(Paciente).all()
            titulo = 'Reporte de Consultas'
        elif tipo == 'cirugias':
            datos = Cirugia.query.join(Paciente).all()
            titulo = 'Reporte de Cirugías'
        elif tipo == 'ortodoncia':
            datos = Ortodoncia.query.join(Paciente).all()
            titulo = 'Reporte de Ortodoncia'
        else:
            datos = []
            titulo = 'Reporte'
        return render_template('reporte.html', datos=datos, titulo=titulo, tipo=tipo)
    except Exception as e:
        flash('Error al generar reporte', 'error')
        return redirect(url_for('dashboard'))

# RUTAS PARA HISTORIAS CLÍNICAS
@app.route('/historias')
def listar_historias():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    historias = HistoriaClinica.query.join(Paciente).join(Odontologo).order_by(HistoriaClinica.fecha_creacion.desc()).all()
    return render_template('historias/listar.html', historias=historias)

@app.route('/historias/nueva', methods=['GET', 'POST'])
def nueva_historia():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        try:
            # Obtener el odontólogo del usuario actual
            odontologo = Odontologo.query.filter_by(usuario_id=session['user_id']).first()
            odontologo_id = odontologo.id if odontologo else None
            
            historia = HistoriaClinica(
                paciente_id=request.form['paciente_id'],
                odontologo_id=odontologo_id,
                motivo_consulta=request.form.get('motivo_consulta'),
                antecedentes_personales=request.form.get('antecedentes_personales'),
                antecedentes_familiares=request.form.get('antecedentes_familiares'),
                examen_clinico=request.form.get('examen_clinico'),
                diagnostico_principal=request.form.get('diagnostico_principal'),
                diagnosticos_secundarios=request.form.get('diagnosticos_secundarios'),
                plan_tratamiento=request.form.get('plan_tratamiento'),
                observaciones_generales=request.form.get('observaciones_generales')
            )
            db.session.add(historia)
            db.session.commit()
            flash('Historia clínica creada exitosamente', 'success')
            return redirect(url_for('detalle_paciente', id=historia.paciente_id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear historia clínica: {str(e)}', 'error')
    
    pacientes = Paciente.query.filter_by(activo=True).all()
    paciente_id = request.args.get('paciente_id')
    return render_template('historias/nueva.html', pacientes=pacientes, paciente_id=paciente_id)

@app.route('/historias/<int:id>/ver')
def ver_historia(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    historia = HistoriaClinica.query.get_or_404(id)
    observaciones = ObservacionClinica.query.filter_by(historia_id=id).order_by(ObservacionClinica.fecha.desc()).all()
    return render_template('historias/ver.html', historia=historia, observaciones=observaciones)

@app.route('/historias/<int:id>/observacion', methods=['GET', 'POST'])
def nueva_observacion(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    historia = HistoriaClinica.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            # Obtener el odontólogo del usuario actual
            odontologo = Odontologo.query.filter_by(usuario_id=session['user_id']).first()
            odontologo_id = odontologo.id if odontologo else None
            
            observacion = ObservacionClinica(
                historia_id=id,
                odontologo_id=odontologo_id,
                tipo=request.form.get('tipo'),
                observacion=request.form['observacion'],
                tratamiento_realizado=request.form.get('tratamiento_realizado'),
                recomendaciones=request.form.get('recomendaciones'),
                proxima_cita=datetime.strptime(request.form['proxima_cita'], '%Y-%m-%d').date() if request.form.get('proxima_cita') else None
            )
            db.session.add(observacion)
            db.session.commit()
            flash('Observación agregada exitosamente', 'success')
            return redirect(url_for('ver_historia', id=id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al agregar observación: {str(e)}', 'error')
    
    return render_template('historias/observacion.html', historia=historia)

# RUTAS PARA GESTIÓN DE ODONTÓLOGOS
@app.route('/odontologos')
def listar_odontologos():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    # Solo admin puede ver todos los odontólogos
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    odontologos = Odontologo.query.join(Usuario).order_by(Odontologo.apellidos).all()
    return render_template('odontologos/listar.html', odontologos=odontologos)

@app.route('/odontologos/nuevo', methods=['GET', 'POST'])
def nuevo_odontologo():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        try:
            # Crear usuario primero
            usuario = Usuario(
                username=request.form['username'],
                rol='odontologo'
            )
            usuario.set_password(request.form['password'])
            db.session.add(usuario)
            db.session.flush()  # Para obtener el ID del usuario
            
            # Crear odontólogo
            odontologo = Odontologo(
                nombres=request.form['nombres'],
                apellidos=request.form['apellidos'],
                numero_colegiatura=request.form['numero_colegiatura'],
                especialidad=request.form.get('especialidad'),
                telefono=request.form.get('telefono'),
                email=request.form.get('email'),
                años_experiencia=int(request.form.get('anos_experiencia', 0)) if request.form.get('anos_experiencia') else None,
                consultorio_id=int(request.form.get('consultorio_id')) if request.form.get('consultorio_id') else None,
                usuario_id=usuario.id
            )
            db.session.add(odontologo)
            db.session.commit()
            flash('Odontólogo registrado exitosamente', 'success')
            return redirect(url_for('listar_odontologos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al registrar odontólogo: {str(e)}', 'error')
    
    consultorios = Consultorio.query.filter_by(activo=True).all()
    return render_template('odontologos/nuevo.html', consultorios=consultorios)

@app.route('/odontologos/<int:id>/editar', methods=['GET', 'POST'])
def editar_odontologo(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    odontologo = Odontologo.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            odontologo.nombres = request.form['nombres']
            odontologo.apellidos = request.form['apellidos']
            odontologo.numero_colegiatura = request.form['numero_colegiatura']
            odontologo.especialidad = request.form.get('especialidad')
            odontologo.telefono = request.form.get('telefono')
            odontologo.email = request.form.get('email')
            odontologo.años_experiencia = int(request.form.get('anos_experiencia', 0)) if request.form.get('anos_experiencia') else None
            odontologo.consultorio_id = int(request.form.get('consultorio_id')) if request.form.get('consultorio_id') else None
            odontologo.activo = 'activo' in request.form
            
            # Actualizar username si se proporciona
            if request.form.get('username'):
                odontologo.usuario.username = request.form['username']
            
            # Actualizar contraseña si se proporciona
            if request.form.get('password'):
                odontologo.usuario.set_password(request.form['password'])
            
            db.session.commit()
            flash('Odontólogo actualizado exitosamente', 'success')
            return redirect(url_for('listar_odontologos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar odontólogo: {str(e)}', 'error')
    
    consultorios = Consultorio.query.filter_by(activo=True).all()
    return render_template('odontologos/editar.html', odontologo=odontologo, consultorios=consultorios)

@app.route('/odontologos/<int:id>/desactivar', methods=['POST'])
def desactivar_odontologo(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        odontologo = Odontologo.query.get_or_404(id)
        odontologo.activo = False
        db.session.commit()
        flash('Odontólogo desactivado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al desactivar odontólogo: {str(e)}', 'error')
    
    return redirect(url_for('listar_odontologos'))

@app.route('/odontologos/<int:id>/activar', methods=['POST'])
def activar_odontologo(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        odontologo = Odontologo.query.get_or_404(id)
        odontologo.activo = True
        db.session.commit()
        flash('Odontólogo activado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al activar odontólogo: {str(e)}', 'error')
    
    return redirect(url_for('listar_odontologos'))

# RUTAS PARA GESTIÓN DE CONSULTORIOS
@app.route('/consultorios')
def listar_consultorios():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    consultorios = Consultorio.query.order_by(Consultorio.nombre).all()
    return render_template('consultorios/listar.html', consultorios=consultorios)

@app.route('/consultorios/nuevo', methods=['GET', 'POST'])
def nuevo_consultorio():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        try:
            consultorio = Consultorio(
                nombre=request.form['nombre'],
                direccion=request.form['direccion'],
                telefono=request.form.get('telefono'),
                email=request.form.get('email'),
                horario_atencion=request.form.get('horario_atencion'),
                especialidades=request.form.get('especialidades')
            )
            db.session.add(consultorio)
            db.session.commit()
            flash('Consultorio registrado exitosamente', 'success')
            return redirect(url_for('listar_consultorios'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al registrar consultorio: {str(e)}', 'error')
    
    return render_template('consultorios/nuevo.html')

@app.route('/consultorios/<int:id>/editar', methods=['GET', 'POST'])
def editar_consultorio(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    consultorio = Consultorio.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            consultorio.nombre = request.form['nombre']
            consultorio.direccion = request.form['direccion']
            consultorio.telefono = request.form.get('telefono')
            consultorio.email = request.form.get('email')
            consultorio.horario_atencion = request.form.get('horario_atencion')
            consultorio.especialidades = request.form.get('especialidades')
            consultorio.activo = 'activo' in request.form
            
            db.session.commit()
            flash('Consultorio actualizado exitosamente', 'success')
            return redirect(url_for('listar_consultorios'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar consultorio: {str(e)}', 'error')
    
    return render_template('consultorios/editar.html', consultorio=consultorio)

@app.route('/consultorios/<int:id>/detalle')
def detalle_consultorio(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    consultorio = Consultorio.query.get_or_404(id)
    # Obtener odontólogos asignados al consultorio
    odontologos = Odontologo.query.filter_by(consultorio_id=id).all()
    
    return render_template('consultorios/detalle.html', consultorio=consultorio, odontologos=odontologos)

@app.route('/consultorios/<int:id>/desactivar', methods=['POST'])
def desactivar_consultorio(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        consultorio = Consultorio.query.get_or_404(id)
        consultorio.activo = False
        db.session.commit()
        flash('Consultorio desactivado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al desactivar consultorio: {str(e)}', 'error')
    
    return redirect(url_for('listar_consultorios'))

@app.route('/consultorios/<int:id>/activar', methods=['POST'])
def activar_consultorio(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    if session.get('rol') != 'admin':
        flash('Acceso denegado', 'error')
        return redirect(url_for('dashboard'))
    
    try:
        consultorio = Consultorio.query.get_or_404(id)
        consultorio.activo = True
        db.session.commit()
        flash('Consultorio activado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al activar consultorio: {str(e)}', 'error')
    
    return redirect(url_for('listar_consultorios'))

# MANEJO DE ERRORES
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    db.session.rollback()
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Crear las tablas de la base de datos al iniciar
    create_tables()
    # Render define PORT automáticamente; en local usa 5000
    app.run(
        debug=os.environ.get('FLASK_DEBUG', 'false').lower() == 'true',
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000))
    )
