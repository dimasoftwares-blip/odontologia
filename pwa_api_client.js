// Configuración de la API
const API_BASE_URL = 'http://192.168.0.31:5000/api';

class OdontologiaAPI {
    constructor() {
        this.baseUrl = API_BASE_URL;
    }

    // Método para hacer peticiones HTTP
    async makeRequest(endpoint, options = {}) {
        try {
            const url = `${this.baseUrl}${endpoint}`;
            const response = await fetch(url, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Error en la petición:', error);
            throw error;
        }
    }

    // Verificar que la API está funcionando
    async healthCheck() {
        return await this.makeRequest('/health');
    }

    // ========== PACIENTES ==========
    
    // Obtener todos los pacientes
    async getPacientes() {
        return await this.makeRequest('/pacientes');
    }

    // Crear un nuevo paciente
    async createPaciente(pacienteData) {
        return await this.makeRequest('/pacientes', {
            method: 'POST',
            body: JSON.stringify(pacienteData)
        });
    }

    // ========== CITAS ==========
    
    // Obtener todas las citas
    async getCitas() {
        return await this.makeRequest('/citas');
    }

    // Crear una nueva cita
    async createCita(citaData) {
        return await this.makeRequest('/citas', {
            method: 'POST',
            body: JSON.stringify(citaData)
        });
    }
}

// Instancia global de la API
const api = new OdontologiaAPI();

// ========== EJEMPLOS DE USO ==========

// Función para verificar la conexión
async function testConnection() {
    try {
        const result = await api.healthCheck();
        console.log('✅ Conexión exitosa:', result);
        return true;
    } catch (error) {
        console.error('❌ Error de conexión:', error);
        alert('No se pudo conectar con el servidor en la PC. Verifica:\n1. Que la API esté ejecutándose\n2. Que estés en la misma red WiFi\n3. Que el firewall permita conexiones');
        return false;
    }
}

// Función para cargar pacientes
async function loadPacientes() {
    try {
        const response = await api.getPacientes();
        if (response.success) {
            displayPacientes(response.data);
        }
    } catch (error) {
        console.error('Error cargando pacientes:', error);
    }
}

// Función para mostrar pacientes en el HTML
function displayPacientes(pacientes) {
    const container = document.getElementById('pacientes-list');
    if (!container) return;

    container.innerHTML = pacientes.map(paciente => `
        <div class="paciente-card">
            <h3>${paciente.nombre}</h3>
            <p>📞 ${paciente.telefono}</p>
            <p>✉️ ${paciente.email}</p>
        </div>
    `).join('');
}

// Función para crear un nuevo paciente
async function createNewPaciente(formData) {
    try {
        const pacienteData = {
            nombre: formData.get('nombre'),
            telefono: formData.get('telefono'),
            email: formData.get('email')
        };

        const response = await api.createPaciente(pacienteData);
        
        if (response.success) {
            alert('✅ Paciente creado exitosamente');
            loadPacientes(); // Recargar la lista
        }
    } catch (error) {
        console.error('Error creando paciente:', error);
        alert('❌ Error al crear el paciente');
    }
}

// Función para cargar citas
async function loadCitas() {
    try {
        const response = await api.getCitas();
        if (response.success) {
            displayCitas(response.data);
        }
    } catch (error) {
        console.error('Error cargando citas:', error);
    }
}

// Función para mostrar citas
function displayCitas(citas) {
    const container = document.getElementById('citas-list');
    if (!container) return;

    container.innerHTML = citas.map(cita => `
        <div class="cita-card">
            <h3>${cita.paciente_nombre}</h3>
            <p>📅 ${cita.fecha}</p>
            <p>🕐 ${cita.hora}</p>
            <p>📝 ${cita.motivo}</p>
        </div>
    `).join('');
}

// ========== INICIALIZACIÓN ==========

// Cuando carga la página
document.addEventListener('DOMContentLoaded', async function() {
    console.log('🚀 Iniciando PWA Odontología...');
    
    // Verificar conexión con la PC
    const connected = await testConnection();
    
    if (connected) {
        // Cargar datos iniciales
        await loadPacientes();
        await loadCitas();
    }
});

// Service Worker para PWA (opcional)
if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('./sw.js')
        .then(registration => console.log('SW registered'))
        .catch(error => console.log('SW registration failed'));
}
