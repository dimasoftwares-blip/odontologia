from flask import Flask, jsonify, request
from flask_cors import CORS
import MySQLdb
import json

app = Flask(__name__)
# Permitir CORS para que la PWA desde el celular pueda conectarse
CORS(app, origins=['*'])

# Configuración de la base de datos
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'passwd': 'tu_password',  # Cambia esto por tu password de MySQL
    'db': 'odontologia'
}

def get_db_connection():
    """Obtiene una conexión a la base de datos"""
    try:
        conn = MySQLdb.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"Error conectando a la base de datos: {e}")
        return None

@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint para verificar que la API está funcionando"""
    return jsonify({
        'status': 'OK',
        'message': 'API funcionando correctamente',
        'ip': '192.168.0.31'
    })

@app.route('/api/pacientes', methods=['GET'])
def get_pacientes():
    """Obtiene todos los pacientes"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a la base de datos'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM pacientes")
        pacientes = cursor.fetchall()
        
        # Convertir a formato JSON
        pacientes_list = []
        for paciente in pacientes:
            pacientes_list.append({
                'id': paciente[0],
                'nombre': paciente[1],
                'telefono': paciente[2],
                'email': paciente[3]
                # Añade más campos según tu estructura
            })
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': pacientes_list
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/pacientes', methods=['POST'])
def create_paciente():
    """Crea un nuevo paciente"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a la base de datos'}), 500
    
    try:
        data = request.get_json()
        cursor = conn.cursor()
        
        query = """INSERT INTO pacientes (nombre, telefono, email) 
                   VALUES (%s, %s, %s)"""
        cursor.execute(query, (data['nombre'], data['telefono'], data['email']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Paciente creado exitosamente'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/citas', methods=['GET'])
def get_citas():
    """Obtiene todas las citas"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a la base de datos'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.*, p.nombre as paciente_nombre 
            FROM citas c 
            JOIN pacientes p ON c.paciente_id = p.id
        """)
        citas = cursor.fetchall()
        
        citas_list = []
        for cita in citas:
            citas_list.append({
                'id': cita[0],
                'paciente_id': cita[1],
                'fecha': str(cita[2]),
                'hora': str(cita[3]),
                'motivo': cita[4],
                'paciente_nombre': cita[5]
            })
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'data': citas_list
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/citas', methods=['POST'])
def create_cita():
    """Crea una nueva cita"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Error de conexión a la base de datos'}), 500
    
    try:
        data = request.get_json()
        cursor = conn.cursor()
        
        query = """INSERT INTO citas (paciente_id, fecha, hora, motivo) 
                   VALUES (%s, %s, %s, %s)"""
        cursor.execute(query, (
            data['paciente_id'],
            data['fecha'],
            data['hora'],
            data['motivo']
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Cita creada exitosamente'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Iniciando API Server...")
    print("📍 IP Local: 192.168.0.31")
    print("🔗 Accede desde tu celular: http://192.168.0.31:5000")
    print("✅ Health check: http://192.168.0.31:5000/api/health")
    
    # Ejecutar en la IP local para permitir conexiones externas
    app.run(host='0.0.0.0', port=5000, debug=True)
