"""
Sistema básico para upload de radiografías
Este es un ejemplo de cómo implementar el upload de imágenes
"""

import os
from werkzeug.utils import secure_filename
from flask import request, flash
import uuid
from datetime import datetime

# Configuración
UPLOAD_FOLDER = 'static/uploads/radiografias'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'dcm'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def allowed_file(filename):
    """Verificar si el archivo tiene una extensión permitida"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def upload_radiografia(paciente_id, historia_id, file, descripcion="", tipo_radiografia="", zona_anatomica=""):
    """
    Función para subir una radiografía
    
    Args:
        paciente_id: ID del paciente
        historia_id: ID de la historia clínica
        file: Archivo subido
        descripcion: Descripción de la radiografía
        tipo_radiografia: Tipo (periapical, panorámica, etc.)
        zona_anatomica: Zona anatómica
    
    Returns:
        dict: Resultado del upload
    """
    
    if not file or file.filename == '':
        return {'success': False, 'message': 'No se seleccionó archivo'}
    
    if not allowed_file(file.filename):
        return {'success': False, 'message': 'Tipo de archivo no permitido'}
    
    # Generar nombre único para el archivo
    file_extension = file.filename.rsplit('.', 1)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
    
    # Crear directorio si no existe
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    # Ruta completa del archivo
    file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    
    try:
        # Guardar archivo
        file.save(file_path)
        
        # Aquí crearías el registro en la base de datos
        # Ejemplo:
        # radiografia = Radiografia(
        #     historia_id=historia_id,
        #     odontologo_id=session.get('user_id'),
        #     fecha=datetime.now().date(),
        #     tipo_radiografia=tipo_radiografia,
        #     zona_anatomica=zona_anatomica,
        #     nombre_archivo=unique_filename,
        #     ruta_archivo=file_path,
        #     descripcion=descripcion
        # )
        # db.session.add(radiografia)
        # db.session.commit()
        
        return {
            'success': True, 
            'message': 'Radiografía subida exitosamente',
            'filename': unique_filename,
            'file_path': file_path
        }
        
    except Exception as e:
        return {'success': False, 'message': f'Error al subir archivo: {str(e)}'}

# Ejemplo de ruta Flask para el upload
"""
@app.route('/radiografias/upload', methods=['POST'])
def upload_radiografia_route():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    paciente_id = request.form.get('paciente_id')
    historia_id = request.form.get('historia_id')
    file = request.files.get('radiografia')
    
    resultado = upload_radiografia(
        paciente_id=paciente_id,
        historia_id=historia_id,
        file=file,
        descripcion=request.form.get('descripcion', ''),
        tipo_radiografia=request.form.get('tipo_radiografia', ''),
        zona_anatomica=request.form.get('zona_anatomica', '')
    )
    
    if resultado['success']:
        flash(resultado['message'], 'success')
    else:
        flash(resultado['message'], 'error')
    
    return redirect(request.referrer)
"""
