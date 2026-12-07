from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
from datetime import datetime, date, timedelta
import json
import os
from werkzeug.utils import secure_filename

# Importar modelos
from models import Paciente, Usuario, Odontologo
from models_advanced import (
    InteraccionPaciente, Recordatorio, Diente, EstadoDental, 
    Odontograma, DetalleOdontograma, PlanTratamiento, FaseTratamiento,
    TratamientoFoto, AlertaMedica, ProcedimientoTemplate, CitaEspera,
    ConfiguracionReporte, MetricaFinanciera, IntegracionCalendario
)
from db import db

def register_advanced_routes(app):
    """Registrar todas las rutas avanzadas"""
    
    # ============ ODONTOGRAMA DIGITAL ============
    
    @app.route('/odontograma/<int:paciente_id>')
    def odontograma_paciente(paciente_id):
        """Mostrar el odontograma digital del paciente (vista con arcos)"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        try:
            paciente = Paciente.query.get_or_404(paciente_id)
            dientes = Diente.query.order_by(Diente.numero).all()
            estados_dentales = EstadoDental.query.all()
            
            alertas_criticas = AlertaMedica.query.filter_by(
                paciente_id=paciente_id,
                activa=True,
                gravedad='critica'
            ).all()
            
            # Usar la nueva vista con arcos dentales
            return render_template('odontograma/boca.html',
                                 paciente=paciente,
                                 dientes=dientes,
                                 estados_dentales=estados_dentales,
                                 alertas_criticas=alertas_criticas)
        except Exception as e:
            flash(f'Error al cargar odontograma: {str(e)}', 'error')
            return redirect(url_for('detalle_paciente', id=paciente_id))
    
    @app.route('/odontograma/boca/<int:paciente_id>')
    def odontograma_boca(paciente_id):
        """Mostrar el odontograma en vista de boca (avanzado)"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        try:
            paciente = Paciente.query.get_or_404(paciente_id)
            dientes = Diente.query.order_by(Diente.numero).all()
            estados_dentales = EstadoDental.query.all()
            alertas_criticas = AlertaMedica.query.filter_by(
                paciente_id=paciente_id,
                activa=True,
                gravedad='critica'
            ).all()
            return render_template('odontograma/boca.html',
                                   paciente=paciente,
                                   dientes=dientes,
                                   estados_dentales=estados_dentales,
                                   alertas_criticas=alertas_criticas)
        except Exception as e:
            flash(f'Error al cargar odontograma avanzado: {str(e)}', 'error')
            return redirect(url_for('detalle_paciente', id=paciente_id))
    
    @app.route('/odontograma/boca')
    def odontograma_boca_selector():
        """Selector de paciente para la vista de boca"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        pacientes = Paciente.query.filter_by(activo=True).order_by(Paciente.apellido, Paciente.nombre).all()
        return render_template('odontograma/seleccionar_boca.html', pacientes=pacientes)
    
    @app.route('/pacientes/<int:paciente_id>/odontograma')
    def paciente_odontograma(paciente_id):
        """Alias para odontograma del paciente"""
        return redirect(url_for('odontograma_paciente', paciente_id=paciente_id))
    
    @app.route('/odontograma/guardar', methods=['POST'])
    def guardar_odontograma():
        """Guardar o actualizar odontograma del paciente"""
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': 'No autorizado'}), 401
        
        try:
            data = request.get_json()
            paciente_id = data['paciente_id']
            odontograma_data = data['odontograma_data']
            
            # Obtener el odontólogo actual
            odontologo = Odontologo.query.filter_by(usuario_id=session['user_id']).first()
            if not odontologo:
                return jsonify({'success': False, 'message': 'Usuario no es odontólogo'}), 400
            
            # Buscar odontograma existente o crear uno nuevo
            odontograma = Odontograma.query.filter_by(
                paciente_id=paciente_id,
                activo=True
            ).first()
            
            if not odontograma:
                odontograma = Odontograma(
                    paciente_id=paciente_id,
                    odontologo_id=odontologo.id,
                    version=1
                )
                db.session.add(odontograma)
                db.session.flush()
            else:
                # Versionar el odontograma
                odontograma.version += 1
                odontograma.fecha_actualizacion = datetime.utcnow()
            
            # Eliminar detalles anteriores para esta versión
            DetalleOdontograma.query.filter_by(odontograma_id=odontograma.id).delete()
            
            # Agregar nuevos detalles
            for diente_id, detalle_data in odontograma_data.items():
                detalle = DetalleOdontograma(
                    odontograma_id=odontograma.id,
                    diente_id=int(diente_id),
                    estado_dental_id=int(detalle_data['estado_dental_id']),
                    caras_afectadas=detalle_data.get('caras_afectadas', []),
                    observaciones=detalle_data.get('observaciones', ''),
                    costo_estimado=detalle_data.get('costo_estimado'),
                    fecha_tratamiento=datetime.strptime(detalle_data['fecha_tratamiento'], '%Y-%m-%d').date() if detalle_data.get('fecha_tratamiento') else None,
                    urgencia=detalle_data.get('urgencia', 'baja')
                )
                db.session.add(detalle)
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Odontograma guardado exitosamente',
                'odontograma_id': odontograma.id,
                'version': odontograma.version
            })
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/odontograma/cargar/<int:paciente_id>')
    def cargar_odontograma(paciente_id):
        """Cargar odontograma existente del paciente"""
        try:
            odontograma = Odontograma.query.filter_by(
                paciente_id=paciente_id,
                activo=True
            ).first()
            
            estados_dentales = EstadoDental.query.all()
            
            if not odontograma:
                return jsonify({
                    'success': True,
                    'odontograma': None,
                    'estados_dentales': [
                        {
                            'id': e.id,
                            'codigo': e.codigo,
                            'nombre': e.nombre,
                            'color_hex': e.color_hex
                        } for e in estados_dentales
                    ]
                })
            
            detalles = []
            for detalle in odontograma.detalles:
                detalles.append({
                    'diente_id': detalle.diente_id,
                    'estado_dental_id': detalle.estado_dental_id,
                    'caras_afectadas': detalle.caras_afectadas,
                    'observaciones': detalle.observaciones,
                    'costo_estimado': float(detalle.costo_estimado) if detalle.costo_estimado else None,
                    'fecha_tratamiento': detalle.fecha_tratamiento.isoformat() if detalle.fecha_tratamiento else None,
                    'urgencia': detalle.urgencia
                })
            
            return jsonify({
                'success': True,
                'odontograma': {
                    'id': odontograma.id,
                    'version': odontograma.version,
                    'fecha_actualizacion': odontograma.fecha_actualizacion.isoformat(),
                    'detalles': detalles
                },
                'estados_dentales': [
                    {
                        'id': e.id,
                        'codigo': e.codigo,
                        'nombre': e.nombre,
                        'color_hex': e.color_hex
                    } for e in estados_dentales
                ]
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/odontograma/nuevo')
    def nuevo_odontograma():
        """Seleccionar paciente para crear nuevo odontograma"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        pacientes = Paciente.query.filter_by(activo=True).all()
        return render_template('odontograma/seleccionar_paciente.html', pacientes=pacientes)
    
    @app.route('/odontograma/test')
    def test_odontograma():
        """Ruta de prueba para el odontograma (usando primer paciente disponible)"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        # Obtener el primer paciente disponible para pruebas
        paciente = Paciente.query.filter_by(activo=True).first()
        if not paciente:
            flash('No hay pacientes disponibles para probar el odontograma', 'warning')
            return redirect(url_for('listar_pacientes'))
        
        return redirect(url_for('odontograma_paciente', paciente_id=paciente.id))
    
    # ============ HISTORIAL DE INTERACCIONES ============
    
    @app.route('/pacientes/<int:paciente_id>/interacciones')
    def historial_interacciones(paciente_id):
        """Ver historial completo de interacciones con el paciente"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        paciente = Paciente.query.get_or_404(paciente_id)
        interacciones = InteraccionPaciente.query.filter_by(
            paciente_id=paciente_id
        ).order_by(InteraccionPaciente.fecha_interaccion.desc()).all()
        
        return render_template('pacientes/historial_interacciones.html',
                             paciente=paciente,
                             interacciones=interacciones)
    
    @app.route('/pacientes/<int:paciente_id>/interacciones/nueva', methods=['GET', 'POST'])
    def nueva_interaccion(paciente_id):
        """Registrar nueva interacción con el paciente"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        paciente = Paciente.query.get_or_404(paciente_id)
        
        if request.method == 'POST':
            try:
                interaccion = InteraccionPaciente(
                    paciente_id=paciente_id,
                    usuario_id=session['user_id'],
                    tipo=request.form['tipo'],
                    direccion=request.form.get('direccion', 'saliente'),
                    asunto=request.form.get('asunto'),
                    contenido=request.form.get('contenido'),
                    duracion=int(request.form['duracion']) if request.form.get('duracion') else None,
                    estado=request.form.get('estado', 'completada'),
                    notas=request.form.get('notas')
                )
                
                db.session.add(interaccion)
                db.session.commit()
                
                flash('Interacción registrada exitosamente', 'success')
                return redirect(url_for('historial_interacciones', paciente_id=paciente_id))
                
            except Exception as e:
                db.session.rollback()
                flash(f'Error al registrar interacción: {str(e)}', 'error')
        
        return render_template('pacientes/nueva_interaccion.html', paciente=paciente)
    
    # ============ SISTEMA DE RECORDATORIOS ============
    
    @app.route('/recordatorios')
    def listar_recordatorios():
        """Listar todos los recordatorios pendientes"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        recordatorios_pendientes = Recordatorio.query.filter_by(
            estado='pendiente'
        ).order_by(Recordatorio.fecha_programada).all()
        
        recordatorios_enviados = Recordatorio.query.filter_by(
            estado='enviado'
        ).order_by(Recordatorio.fecha_enviado.desc()).limit(50).all()
        
        return render_template('recordatorios/listar.html',
                             recordatorios_pendientes=recordatorios_pendientes,
                             recordatorios_enviados=recordatorios_enviados)
    
    @app.route('/recordatorios/crear', methods=['GET', 'POST'])
    def crear_recordatorio():
        """Crear nuevo recordatorio"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        if request.method == 'POST':
            try:
                recordatorio = Recordatorio(
                    paciente_id=request.form['paciente_id'],
                    consulta_id=request.form.get('consulta_id') if request.form.get('consulta_id') else None,
                    tipo=request.form['tipo'],
                    metodo=request.form['metodo'],
                    mensaje=request.form['mensaje'],
                    fecha_programada=datetime.strptime(request.form['fecha_programada'], '%Y-%m-%dT%H:%M')
                )
                
                db.session.add(recordatorio)
                db.session.commit()
                
                flash('Recordatorio programado exitosamente', 'success')
                return redirect(url_for('listar_recordatorios'))
                
            except Exception as e:
                db.session.rollback()
                flash(f'Error al crear recordatorio: {str(e)}', 'error')
        
        pacientes = Paciente.query.filter_by(activo=True).all()
        return render_template('recordatorios/crear.html', pacientes=pacientes)
    
    # ============ PLANES DE TRATAMIENTO ============
    
    @app.route('/planes-tratamiento')
    def listar_planes_tratamiento():
        """Listar planes de tratamiento"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        planes = PlanTratamiento.query.join(Paciente).order_by(
            PlanTratamiento.fecha_creacion.desc()
        ).all()
        
        return render_template('planes/listar.html', planes=planes)
    
    @app.route('/planes-tratamiento/nuevo', methods=['GET', 'POST'])
    def nuevo_plan_tratamiento():
        """Crear nuevo plan de tratamiento"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        if request.method == 'POST':
            try:
                odontologo = Odontologo.query.filter_by(usuario_id=session['user_id']).first()
                
                plan = PlanTratamiento(
                    paciente_id=request.form['paciente_id'],
                    odontologo_id=odontologo.id if odontologo else None,
                    titulo=request.form['titulo'],
                    descripcion=request.form.get('descripcion'),
                    fecha_inicio=datetime.strptime(request.form['fecha_inicio'], '%Y-%m-%d').date() if request.form.get('fecha_inicio') else None,
                    fecha_fin_estimada=datetime.strptime(request.form['fecha_fin_estimada'], '%Y-%m-%d').date() if request.form.get('fecha_fin_estimada') else None,
                    costo_total_estimado=float(request.form['costo_total_estimado']) if request.form.get('costo_total_estimado') else None,
                    prioridad=request.form.get('prioridad', 'media'),
                    notas_generales=request.form.get('notas_generales')
                )
                
                db.session.add(plan)
                db.session.commit()
                
                flash('Plan de tratamiento creado exitosamente', 'success')
                return redirect(url_for('detalle_plan_tratamiento', id=plan.id))
                
            except Exception as e:
                db.session.rollback()
                flash(f'Error al crear plan: {str(e)}', 'error')
        
        pacientes = Paciente.query.filter_by(activo=True).all()
        return render_template('planes/nuevo.html', pacientes=pacientes)
    
    @app.route('/planes-tratamiento/<int:id>')
    def detalle_plan_tratamiento(id):
        """Ver detalle de plan de tratamiento"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        plan = PlanTratamiento.query.get_or_404(id)
        fases = FaseTratamiento.query.filter_by(plan_id=id).order_by(FaseTratamiento.numero_fase).all()
        fotos = TratamientoFoto.query.filter_by(plan_id=id).order_by(TratamientoFoto.fecha_toma.desc()).all()
        
        return render_template('planes/detalle.html', plan=plan, fases=fases, fotos=fotos)
    
    # ============ ALERTAS MÉDICAS ============
    
    @app.route('/alertas-medicas')
    def listar_alertas_medicas():
        """Listar alertas médicas activas"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        alertas = AlertaMedica.query.filter_by(activa=True).join(Paciente).order_by(
            AlertaMedica.gravedad.desc(),
            AlertaMedica.fecha_creacion.desc()
        ).all()
        
        return render_template('alertas/listar.html', alertas=alertas)
    
    @app.route('/alertas-medicas/nueva', methods=['GET', 'POST'])
    def nueva_alerta_medica():
        """Crear nueva alerta médica"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        if request.method == 'POST':
            try:
                alerta = AlertaMedica(
                    paciente_id=request.form['paciente_id'],
                    tipo=request.form['tipo'],
                    descripcion=request.form['descripcion'],
                    gravedad=request.form['gravedad'],
                    instrucciones=request.form.get('instrucciones'),
                    medicamentos_contraindicados=request.form.getlist('medicamentos_contraindicados'),
                    procedimientos_contraindicados=request.form.getlist('procedimientos_contraindicados'),
                    usuario_creador_id=session['user_id'],
                    color_alerta=request.form.get('color_alerta', '#ff0000')
                )
                
                db.session.add(alerta)
                db.session.commit()
                
                flash('Alerta médica creada exitosamente', 'success')
                return redirect(url_for('listar_alertas_medicas'))
                
            except Exception as e:
                db.session.rollback()
                flash(f'Error al crear alerta: {str(e)}', 'error')
        
        pacientes = Paciente.query.filter_by(activo=True).all()
        return render_template('alertas/nueva.html', pacientes=pacientes)
    
    # ============ PLANTILLAS DE PROCEDIMIENTOS ============
    
    @app.route('/plantillas-procedimientos')
    def listar_plantillas():
        """Listar plantillas de procedimientos"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        plantillas = ProcedimientoTemplate.query.filter(
            db.or_(
                ProcedimientoTemplate.publico == True,
                ProcedimientoTemplate.odontologo_creador_id == session.get('odontologo_id')
            )
        ).all()
        
        return render_template('plantillas/listar.html', plantillas=plantillas)
    
    @app.route('/procedimientos/plantillas')
    def procedimientos_plantillas():
        """Redireccionar a la ruta correcta de plantillas"""
        return redirect(url_for('listar_plantillas'))
    
    # ============ LISTA DE ESPERA ============
    
    @app.route('/lista-espera')
    def listar_espera():
        """Listar pacientes en lista de espera"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        lista_espera = CitaEspera.query.filter_by(estado='activa').join(Paciente).order_by(
            CitaEspera.prioridad.desc(),
            CitaEspera.fecha_solicitud
        ).all()
        
        return render_template('espera/listar.html', lista_espera=lista_espera)
    
    # ============ DASHBOARD FINANCIERO ============
    
    @app.route('/dashboard-financiero')
    def dashboard_financiero():
        """Dashboard con métricas financieras"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        if session.get('rol') != 'admin':
            flash('Acceso denegado', 'error')
            return redirect(url_for('dashboard'))
        
        # Métricas del mes actual
        hoy = date.today()
        inicio_mes = date(hoy.year, hoy.month, 1)
        
        metricas_mes = MetricaFinanciera.query.filter(
            MetricaFinanciera.fecha >= inicio_mes
        ).all()
        
        # Calcular totales
        ingresos_mes = sum(m.ingresos_consultas + m.ingresos_cirugias + m.ingresos_tratamientos for m in metricas_mes)
        gastos_mes = sum(m.gastos_operacionales + m.gastos_materiales for m in metricas_mes)
        consultas_mes = sum(m.numero_consultas for m in metricas_mes)
        pacientes_nuevos_mes = sum(m.numero_pacientes_nuevos for m in metricas_mes)
        
        # Métricas comparativas (mes anterior)
        inicio_mes_anterior = date(hoy.year, hoy.month - 1 if hoy.month > 1 else 12, 1)
        fin_mes_anterior = inicio_mes - timedelta(days=1)
        
        metricas_mes_anterior = MetricaFinanciera.query.filter(
            MetricaFinanciera.fecha.between(inicio_mes_anterior, fin_mes_anterior)
        ).all()
        
        ingresos_mes_anterior = sum(m.ingresos_consultas + m.ingresos_cirugias + m.ingresos_tratamientos for m in metricas_mes_anterior)
        
        return render_template('financiero/dashboard.html',
                             ingresos_mes=ingresos_mes,
                             gastos_mes=gastos_mes,
                             consultas_mes=consultas_mes,
                             pacientes_nuevos_mes=pacientes_nuevos_mes,
                             ingresos_mes_anterior=ingresos_mes_anterior)
    
    # ============ API ENDPOINTS PARA PWA ============
    
    @app.route('/api/advanced/pacientes/<int:paciente_id>/odontograma')
    def api_odontograma_paciente(paciente_id):
        """API: Obtener odontograma del paciente para PWA"""
        try:
            odontograma = Odontograma.query.filter_by(
                paciente_id=paciente_id,
                activo=True
            ).first()
            
            if not odontograma:
                return jsonify({'success': False, 'message': 'No hay odontograma para este paciente'})
            
            detalles = []
            for detalle in odontograma.detalles:
                detalles.append({
                    'diente_numero': detalle.diente.numero,
                    'estado': detalle.estado_dental.nombre,
                    'color': detalle.estado_dental.color_hex,
                    'urgencia': detalle.urgencia,
                    'observaciones': detalle.observaciones
                })
            
            return jsonify({
                'success': True,
                'odontograma': {
                    'fecha_actualizacion': odontograma.fecha_actualizacion.isoformat(),
                    'version': odontograma.version,
                    'detalles': detalles
                }
            })
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/api/advanced/recordatorios/pendientes')
    def api_recordatorios_pendientes():
        """API: Obtener recordatorios pendientes para PWA"""
        try:
            ahora = datetime.now()
            recordatorios = Recordatorio.query.filter(
                Recordatorio.estado == 'pendiente',
                Recordatorio.fecha_programada <= ahora + timedelta(hours=24)
            ).join(Paciente).all()
            
            resultado = []
            for r in recordatorios:
                resultado.append({
                    'id': r.id,
                    'paciente_nombre': r.paciente.nombre_completo,
                    'tipo': r.tipo,
                    'mensaje': r.mensaje,
                    'fecha_programada': r.fecha_programada.isoformat(),
                    'metodo': r.metodo
                })
            
            return jsonify({'success': True, 'recordatorios': resultado})
            
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/api/estado-dental/<string:codigo>')
    def api_estado_dental(codigo):
        """API: Obtener estado dental por código"""
        try:
            estado = EstadoDental.query.filter_by(codigo=codigo.upper()).first()
            if estado:
                return jsonify({
                    'success': True,
                    'estado': {
                        'id': estado.id,
                        'codigo': estado.codigo,
                        'nombre': estado.nombre,
                        'color_hex': estado.color_hex
                    }
                })
            else:
                return jsonify({'success': False, 'message': 'Estado no encontrado'}), 404
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    @app.route('/odontograma/historial/<int:paciente_id>')
    def historial_odontograma(paciente_id):
        """Ver historial de odontogramas del paciente"""
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        
        try:
            paciente = Paciente.query.get_or_404(paciente_id)
            
            # Obtener todos los odontogramas del paciente ordenados por fecha
            odontogramas = Odontograma.query.filter_by(
                paciente_id=paciente_id
            ).order_by(Odontograma.fecha_actualizacion.desc()).all()
            
            # Obtener estados dentales para el mapeo
            estados_dentales = {e.id: e for e in EstadoDental.query.all()}
            
            return render_template('odontograma/historial.html',
                                 paciente=paciente,
                                 odontogramas=odontogramas,
                                 estados_dentales=estados_dentales)
        except Exception as e:
            flash(f'Error al cargar historial: {str(e)}', 'error')
            return redirect(url_for('detalle_paciente', id=paciente_id))
    
    print("✅ Rutas avanzadas registradas exitosamente")
