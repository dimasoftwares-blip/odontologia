from flask import request, jsonify
from app import app, db, Paciente, HistoriaClinica, Consulta, Cirugia, Ortodoncia, Examen, Radiografia

# CRUD Paciente
@app.route('/pacientes', methods=['POST'])
def crear_paciente():
    data = request.json
    paciente = Paciente(
        nombre=data['nombre'],
        apellido=data['apellido'],
        fecha_nacimiento=data['fecha_nacimiento']
    )
    db.session.add(paciente)
    db.session.commit()
    return jsonify({'id': paciente.id}), 201

@app.route('/pacientes', methods=['GET'])
def listar_pacientes():
    pacientes = Paciente.query.all()
    return jsonify([
        {'id': p.id, 'nombre': p.nombre, 'apellido': p.apellido, 'fecha_nacimiento': str(p.fecha_nacimiento)}
        for p in pacientes
    ])

@app.route('/pacientes/<int:id>', methods=['GET'])
def obtener_paciente(id):
    paciente = Paciente.query.get_or_404(id)
    return jsonify({'id': paciente.id, 'nombre': paciente.nombre, 'apellido': paciente.apellido, 'fecha_nacimiento': str(paciente.fecha_nacimiento)})

@app.route('/pacientes/<int:id>', methods=['PUT'])
def actualizar_paciente(id):
    paciente = Paciente.query.get_or_404(id)
    data = request.json
    paciente.nombre = data.get('nombre', paciente.nombre)
    paciente.apellido = data.get('apellido', paciente.apellido)
    paciente.fecha_nacimiento = data.get('fecha_nacimiento', paciente.fecha_nacimiento)
    db.session.commit()
    return jsonify({'message': 'Paciente actualizado'})

@app.route('/pacientes/<int:id>', methods=['DELETE'])
def eliminar_paciente(id):
    paciente = Paciente.query.get_or_404(id)
    db.session.delete(paciente)
    db.session.commit()
    return jsonify({'message': 'Paciente eliminado'})

# CRUD Historia Clinica
@app.route('/historias', methods=['POST'])
def crear_historia():
    data = request.json
    historia = HistoriaClinica(
        paciente_id=data['paciente_id'],
        fecha=data['fecha'],
        descripcion=data.get('descripcion', '')
    )
    db.session.add(historia)
    db.session.commit()
    return jsonify({'id': historia.id}), 201

@app.route('/historias/<int:id>', methods=['GET'])
def obtener_historia(id):
    historia = HistoriaClinica.query.get_or_404(id)
    return jsonify({'id': historia.id, 'paciente_id': historia.paciente_id, 'fecha': str(historia.fecha), 'descripcion': historia.descripcion})

# CRUD Consulta
@app.route('/consultas', methods=['POST'])
def crear_consulta():
    data = request.json
    consulta = Consulta(
        paciente_id=data['paciente_id'],
        fecha=data['fecha'],
        motivo=data.get('motivo', '')
    )
    db.session.add(consulta)
    db.session.commit()
    return jsonify({'id': consulta.id}), 201

@app.route('/consultas/<int:id>', methods=['GET'])
def obtener_consulta(id):
    consulta = Consulta.query.get_or_404(id)
    return jsonify({'id': consulta.id, 'paciente_id': consulta.paciente_id, 'fecha': str(consulta.fecha), 'motivo': consulta.motivo})

# CRUD Cirugia
@app.route('/cirugias', methods=['POST'])
def crear_cirugia():
    data = request.json
    cirugia = Cirugia(
        paciente_id=data['paciente_id'],
        fecha=data['fecha'],
        tipo=data.get('tipo', ''),
        descripcion=data.get('descripcion', '')
    )
    db.session.add(cirugia)
    db.session.commit()
    return jsonify({'id': cirugia.id}), 201

@app.route('/cirugias/<int:id>', methods=['GET'])
def obtener_cirugia(id):
    cirugia = Cirugia.query.get_or_404(id)
    return jsonify({'id': cirugia.id, 'paciente_id': cirugia.paciente_id, 'fecha': str(cirugia.fecha), 'tipo': cirugia.tipo, 'descripcion': cirugia.descripcion})

# CRUD Ortodoncia
@app.route('/ortodoncias', methods=['POST'])
def crear_ortodoncia():
    data = request.json
    ortodoncia = Ortodoncia(
        paciente_id=data['paciente_id'],
        fecha_inicio=data['fecha_inicio'],
        fecha_fin=data.get('fecha_fin'),
        descripcion=data.get('descripcion', '')
    )
    db.session.add(ortodoncia)
    db.session.commit()
    return jsonify({'id': ortodoncia.id}), 201

@app.route('/ortodoncias/<int:id>', methods=['GET'])
def obtener_ortodoncia(id):
    ortodoncia = Ortodoncia.query.get_or_404(id)
    return jsonify({'id': ortodoncia.id, 'paciente_id': ortodoncia.paciente_id, 'fecha_inicio': str(ortodoncia.fecha_inicio), 'fecha_fin': str(ortodoncia.fecha_fin), 'descripcion': ortodoncia.descripcion})

# CRUD Examen
@app.route('/examenes', methods=['POST'])
def crear_examen():
    data = request.json
    examen = Examen(
        historia_id=data['historia_id'],
        tipo=data.get('tipo', ''),
        resultado=data.get('resultado', '')
    )
    db.session.add(examen)
    db.session.commit()
    return jsonify({'id': examen.id}), 201

@app.route('/examenes/<int:id>', methods=['GET'])
def obtener_examen(id):
    examen = Examen.query.get_or_404(id)
    return jsonify({'id': examen.id, 'historia_id': examen.historia_id, 'tipo': examen.tipo, 'resultado': examen.resultado})

# CRUD Radiografia
@app.route('/radiografias', methods=['POST'])
def crear_radiografia():
    data = request.json
    radiografia = Radiografia(
        historia_id=data['historia_id'],
        imagen_url=data.get('imagen_url', ''),
        descripcion=data.get('descripcion', '')
    )
    db.session.add(radiografia)
    db.session.commit()
    return jsonify({'id': radiografia.id}), 201

@app.route('/radiografias/<int:id>', methods=['GET'])
def obtener_radiografia(id):
    radiografia = Radiografia.query.get_or_404(id)
    return jsonify({'id': radiografia.id, 'historia_id': radiografia.historia_id, 'imagen_url': radiografia.imagen_url, 'descripcion': radiografia.descripcion})
