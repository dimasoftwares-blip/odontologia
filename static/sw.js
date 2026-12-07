// Service Worker para DimaOdontologia PWA
const CACHE_NAME = 'odonto-system-v1.0.1';
const OFFLINE_URL = '/offline';
const FALLBACK_URL = '/';
const INSTALL_EVENT_HANDLED = 'install-event-handled';

// Recursos para cache inicial
const INITIAL_CACHED_RESOURCES = [
    '/',
    '/dashboard',
    '/static/manifest.json',
    '/static/sw.js',
    // CSS y JS externos
    'https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css',
    'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css',
    'https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js'
];

// Recursos críticos que siempre deben estar disponibles offline
const CRITICAL_RESOURCES = [
    '/dashboard',
    '/pacientes',
    '/consultas',
    '/historias'
];

// Instalación del Service Worker
self.addEventListener('install', (event) => {
    console.log('Service Worker: Instalando...');
    
    event.waitUntil(
        (async () => {
            try {
                const cache = await caches.open(CACHE_NAME);
                
                // Cache inicial de recursos críticos con mejor manejo de errores
                const cachePromises = INITIAL_CACHED_RESOURCES.map(async (resource) => {
                    try {
                        const response = await fetch(resource);
                        if (response.ok) {
                            await cache.put(resource, response.clone());
                        }
                    } catch (error) {
                        console.warn(`No se pudo cachear ${resource}:`, error.message);
                    }
                });
                
                await Promise.allSettled(cachePromises);
                console.log('Service Worker: Recursos iniciales procesados');
                
                // Marcar como instalado para dispositivos móviles
                await cache.put(INSTALL_EVENT_HANDLED, new Response('installed', {
                    headers: { 'Content-Type': 'text/plain' }
                }));
                
            } catch (error) {
                console.error('Service Worker: Error durante la instalación:', error);
            }
        })()
    );
    
    // Forzar activación inmediata para mejor UX en móviles
    self.skipWaiting();
});

// Activación del Service Worker
self.addEventListener('activate', (event) => {
    console.log('Service Worker: Activando...');
    
    event.waitUntil(
        (async () => {
            // Limpiar caches antiguos
            const cacheNames = await caches.keys();
            await Promise.all(
                cacheNames
                    .filter(cacheName => cacheName !== CACHE_NAME)
                    .map(cacheName => {
                        console.log('Service Worker: Eliminando cache antiguo:', cacheName);
                        return caches.delete(cacheName);
                    })
            );
            
            // Tomar control de todas las páginas
            await clients.claim();
            console.log('Service Worker: Activado y controlando páginas');
        })()
    );
});

// Interceptar peticiones de red
self.addEventListener('fetch', (event) => {
    const { request } = event;
    
    // Solo manejar peticiones HTTP/HTTPS y del mismo origen
    if (!request.url.startsWith('http') || 
        (!request.url.startsWith(self.location.origin) && 
         !request.url.includes('cdn.jsdelivr.net') && 
         !request.url.includes('cdnjs.cloudflare.com'))) {
        return;
    }
    
    const url = new URL(request.url);
    
    // Estrategias de cache diferentes según el tipo de recurso
    if (request.method === 'GET') {
        if (isStaticResource(url)) {
            // Estrategia Cache First para recursos estáticos
            event.respondWith(cacheFirstStrategy(request));
        } else if (isAPIRequest(url)) {
            // Estrategia Network First para API
            event.respondWith(networkFirstStrategy(request));
        } else if (isNavigationRequest(request)) {
            // Estrategia especial para navegación
            event.respondWith(navigationStrategy(request));
        } else {
            // Estrategia por defecto: Network First
            event.respondWith(networkFirstStrategy(request));
        }
    }
});

// Estrategia Cache First (para recursos estáticos)
async function cacheFirstStrategy(request) {
    try {
        const cachedResponse = await caches.match(request);
        if (cachedResponse) {
            return cachedResponse;
        }
        
        const networkResponse = await fetch(request);
        if (networkResponse.ok) {
            const cache = await caches.open(CACHE_NAME);
            cache.put(request, networkResponse.clone());
        }
        return networkResponse;
    } catch (error) {
        console.error('Cache First Strategy failed:', error);
        return caches.match(request) || createOfflineResponse();
    }
}

// Estrategia Network First (para contenido dinámico)
async function networkFirstStrategy(request) {
    try {
        const networkResponse = await fetch(request);
        if (networkResponse.ok) {
            const cache = await caches.open(CACHE_NAME);
            cache.put(request, networkResponse.clone());
        }
        return networkResponse;
    } catch (error) {
        console.log('Network failed, trying cache:', request.url);
        const cachedResponse = await caches.match(request);
        if (cachedResponse) {
            return cachedResponse;
        }
        return createOfflineResponse();
    }
}

// Estrategia para navegación
async function navigationStrategy(request) {
    try {
        const networkResponse = await fetch(request);
        if (networkResponse.ok) {
            const cache = await caches.open(CACHE_NAME);
            cache.put(request, networkResponse.clone());
        }
        return networkResponse;
    } catch (error) {
        console.log('Navigation offline, trying cache:', request.url);
        const cachedResponse = await caches.match(request);
        if (cachedResponse) {
            return cachedResponse;
        }
        
        // Si es una página crítica, intentar cargar desde cache
        const url = new URL(request.url);
        for (const criticalPath of CRITICAL_RESOURCES) {
            if (url.pathname === criticalPath) {
                const criticalCache = await caches.match(criticalPath);
                if (criticalCache) {
                    return criticalCache;
                }
            }
        }
        
        return createOfflineResponse();
    }
}

// Funciones auxiliares
function isStaticResource(url) {
    return url.pathname.startsWith('/static/') ||
           url.hostname === 'cdn.jsdelivr.net' ||
           url.hostname === 'cdnjs.cloudflare.com' ||
           url.pathname.endsWith('.css') ||
           url.pathname.endsWith('.js') ||
           url.pathname.endsWith('.png') ||
           url.pathname.endsWith('.jpg') ||
           url.pathname.endsWith('.jpeg') ||
           url.pathname.endsWith('.svg') ||
           url.pathname.endsWith('.ico');
}

function isAPIRequest(url) {
    return url.pathname.startsWith('/api/') ||
           url.searchParams.has('ajax') ||
           url.pathname.includes('ajax');
}

function isNavigationRequest(request) {
    return request.mode === 'navigate' ||
           (request.method === 'GET' && request.headers.get('Accept').includes('text/html'));
}

function createOfflineResponse() {
    return new Response(`
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Sin conexión - DimaOdontologia</title>
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    min-height: 100vh;
                    margin: 0;
                    background: linear-gradient(135deg, #007bff, #0056b3);
                    color: white;
                }
                .offline-container {
                    text-align: center;
                    padding: 2rem;
                    background: rgba(255, 255, 255, 0.1);
                    border-radius: 15px;
                    backdrop-filter: blur(10px);
                }
                .offline-icon {
                    font-size: 4rem;
                    margin-bottom: 1rem;
                }
                h1 { margin: 0 0 1rem 0; }
                p { margin: 0.5rem 0; opacity: 0.9; }
                .retry-btn {
                    background: white;
                    color: #007bff;
                    border: none;
                    padding: 12px 24px;
                    border-radius: 25px;
                    cursor: pointer;
                    margin-top: 1rem;
                    font-weight: 600;
                    transition: transform 0.2s;
                }
                .retry-btn:hover {
                    transform: translateY(-2px);
                }
            </style>
        </head>
        <body>
            <div class="offline-container">
                <div class="offline-icon">🦷</div>
                <h1>Sin conexión</h1>
                <p>DimaOdontologia no está disponible sin conexión a internet.</p>
                <p>Verifica tu conexión e inténtalo de nuevo.</p>
                <button class="retry-btn" onclick="window.location.reload()">
                    Reintentar
                </button>
            </div>
        </body>
        </html>
    `, {
        status: 200,
        headers: {
            'Content-Type': 'text/html; charset=utf-8',
        },
    });
}

// Manejar mensajes del cliente
self.addEventListener('message', (event) => {
    if (event.data && event.data.type === 'SKIP_WAITING') {
        self.skipWaiting();
    }
});

// Sincronización en segundo plano (para futuras implementaciones)
self.addEventListener('sync', (event) => {
    if (event.tag === 'background-sync') {
        event.waitUntil(doBackgroundSync());
    }
});

async function doBackgroundSync() {
    // Aquí se puede implementar sincronización de datos offline
    console.log('Background sync ejecutándose...');
}
