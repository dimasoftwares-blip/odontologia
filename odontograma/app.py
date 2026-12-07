from flask import Flask, render_template, request, jsonify
import json
import os

app = Flask(__name__)

# Diccionario para mapear números de dientes a sus nombres
nombres_dientes = {
    1: "Incisivo Central Superior Derecho",
    2: "Incisivo Lateral Superior Derecho",
    3: "Canino Superior Derecho",
    4: "Primer Premolar Superior Derecho",
    5: "Segundo Premolar Superior Derecho",
    6: "Primer Molar Superior Derecho",
    7: "Segundo Molar Superior Derecho",
    8: "Tercer Molar Superior Derecho",
    9: "Incisivo Central Superior Izquierdo",
    10: "Incisivo Lateral Superior Izquierdo",
    11: "Canino Superior Izquierdo",
    12: "Primer Premolar Superior Izquierdo",
    13: "Segundo Premolar Superior Izquierdo",
    14: "Primer Molar Superior Izquierdo",
    15: "Segundo Molar Superior Izquierdo",
    16: "Tercer Molar Superior Izquierdo",
    17: "Tercer Molar Inferior Izquierdo",
    18: "Segundo Molar Inferior Izquierdo",
    19: "Primer Molar Inferior Izquierdo",
    20: "Segundo Premolar Inferior Izquierdo",
    21: "Primer Premolar Inferior Izquierdo",
    22: "Canino Inferior Izquierdo",
    23: "Incisivo Lateral Inferior Izquierdo",
    24: "Incisivo Central Inferior Izquierdo",
    25: "Incisivo Central Inferior Derecho",
    26: "Incisivo Lateral Inferior Derecho",
    27: "Canino Inferior Derecho",
    28: "Primer Premolar Inferior Derecho",
    29: "Segundo Premolar Inferior Derecho",
    30: "Primer Molar Inferior Derecho",
    31: "Segundo Molar Inferior Derecho",
    32: "Tercer Molar Inferior Derecho"
}

# Archivo para guardar los estados de los dientes
DATA_FILE = "dental_data.json"

def load_dental_data():
    """Cargar datos de los dientes desde archivo JSON"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_dental_data(data):
    """Guardar datos de los dientes en archivo JSON"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f)

@app.route('/')
def index():
    """Página principal con la interfaz de dientes"""
    dental_data = load_dental_data()
    return render_template('index.html', 
                         nombres_dientes=nombres_dientes,
                         dental_data=dental_data)

@app.route('/update_tooth_status', methods=['POST'])
def update_tooth_status():
    """Actualizar el estado de un diente"""
    try:
        tooth_id = int(request.form.get('tooth_id'))
        status = request.form.get('status')
        
        dental_data = load_dental_data()
        dental_data[str(tooth_id)] = status
        save_dental_data(dental_data)
        
        return jsonify({'success': True, 'message': 'Estado actualizado correctamente'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/get_tooth_info/<int:tooth_id>')
def get_tooth_info(tooth_id):
    """Obtener información de un diente específico"""
    dental_data = load_dental_data()
    status = dental_data.get(str(tooth_id), "Ninguno")
    
    return jsonify({
        'name': nombres_dientes.get(tooth_id, f"Diente {tooth_id}"),
        'status': status
    })

@app.route('/reset_all', methods=['POST'])
def reset_all():
    """Resetear todos los estados de los dientes"""
    try:
        save_dental_data({})
        return jsonify({'success': True, 'message': 'Todos los estados han sido reseteados'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True)