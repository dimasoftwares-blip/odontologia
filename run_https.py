#!/usr/bin/env python3
"""
Script para ejecutar la aplicación Flask con HTTPS
Necesario para que PWA funcione en dispositivos móviles
"""

import os
import ssl
from app import app
from OpenSSL import SSL
import socket

def get_local_ip():
    """Obtiene la IP local de la máquina"""
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        return local_ip
    except:
        return "127.0.0.1"

def create_self_signed_cert():
    """
    Crea certificados SSL autofirmados para desarrollo
    """
    cert_file = 'cert.pem'
    key_file = 'key.pem'
    
    if os.path.exists(cert_file) and os.path.exists(key_file):
        print(f"Certificados SSL encontrados: {cert_file}, {key_file}")
        return cert_file, key_file
    
    print("Creando certificados SSL autofirmados...")
    
    # Crear certificados usando OpenSSL
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import serialization
    from datetime import datetime, timedelta
    import ipaddress
    
    try:
        # Generar clave privada
        key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        
        # Generar certificado
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, u"US"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"State"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, u"City"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"OdontoSystem"),
            x509.NameAttribute(NameOID.COMMON_NAME, u"localhost"),
        ])
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.utcnow()
        ).not_valid_after(
            datetime.utcnow() + timedelta(days=365)
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName(u"localhost"),
                x509.DNSName(u"127.0.0.1"),
                x509.DNSName(get_local_ip()),
                x509.IPAddress(ipaddress.IPv4Address(u"127.0.0.1")),
                x509.IPAddress(ipaddress.IPv4Address(get_local_ip())),
            ]),
            critical=False,
        ).sign(key, hashes.SHA256(), default_backend())
        
        # Guardar clave privada
        with open(key_file, "wb") as f:
            f.write(key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            ))
        
        # Guardar certificado
        with open(cert_file, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
        
        print(f"Certificados SSL creados: {cert_file}, {key_file}")
        return cert_file, key_file
        
    except ImportError:
        print("Error: Se requiere la librería 'cryptography' para crear certificados SSL")
        print("Instala con: pip install cryptography")
        print("\nUsando certificados simples con pyOpenSSL...")
        
        # Fallback con pyOpenSSL
        try:
            from OpenSSL import crypto
            
            # Crear clave
            k = crypto.PKey()
            k.generate_key(crypto.TYPE_RSA, 2048)
            
            # Crear certificado
            cert = crypto.X509()
            cert.get_subject().C = "US"
            cert.get_subject().ST = "State"
            cert.get_subject().L = "City"
            cert.get_subject().O = "OdontoSystem"
            cert.get_subject().OU = "Dev"
            cert.get_subject().CN = "localhost"
            cert.set_serial_number(1000)
            cert.gmtime_adj_notBefore(0)
            cert.gmtime_adj_notAfter(365*24*60*60)
            cert.set_issuer(cert.get_subject())
            cert.set_pubkey(k)
            cert.sign(k, 'sha256')
            
            with open(cert_file, "wb") as f:
                f.write(crypto.dump_certificate(crypto.FILETYPE_PEM, cert))
            with open(key_file, "wb") as f:
                f.write(crypto.dump_privatekey(crypto.FILETYPE_PEM, k))
                
            return cert_file, key_file
            
        except ImportError:
            print("Error: Se requiere pyOpenSSL. Instala con: pip install pyOpenSSL")
            return None, None

def run_https():
    """Ejecuta la aplicación Flask con HTTPS"""
    
    # Crear certificados SSL si no existen
    cert_file, key_file = create_self_signed_cert()
    
    if not cert_file or not key_file:
        print("No se pudieron crear los certificados SSL")
        print("Ejecutando sin HTTPS...")
        app.run(host='0.0.0.0', port=5000, debug=True)
        return
    
    # Obtener IP local
    local_ip = get_local_ip()
    
    print("=" * 60)
    print("🦷 OdontoSystem PWA - Servidor HTTPS")
    print("=" * 60)
    print(f"Certificados SSL: {cert_file}, {key_file}")
    print(f"IP Local: {local_ip}")
    print("")
    print("URLs disponibles:")
    print(f"  Local:    https://localhost:5443")
    print(f"  Red:      https://{local_ip}:5443")
    print("")
    print("📱 Para probar PWA en móvil:")
    print(f"   1. Conecta tu móvil a la misma red WiFi")
    print(f"   2. Abre https://{local_ip}:5443 en el navegador móvil")
    print(f"   3. Acepta el certificado autofirmado")
    print(f"   4. El botón de instalación PWA debería aparecer")
    print("")
    print("⚠️  Nota: Acepta el certificado autofirmado en el navegador")
    print("=" * 60)
    
    try:
        # Crear contexto SSL
        context = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
        context.load_cert_chain(cert_file, key_file)
        
        # Ejecutar aplicación Flask con HTTPS
        app.run(
            host='0.0.0.0',
            port=5443,
            debug=True,
            ssl_context=context,
            threaded=True
        )
        
    except Exception as e:
        print(f"Error al iniciar servidor HTTPS: {e}")
        print("Intentando con configuración alternativa...")
        
        try:
            # Alternativa usando tuple de archivos
            app.run(
                host='0.0.0.0',
                port=5443,
                debug=True,
                ssl_context=(cert_file, key_file),
                threaded=True
            )
        except Exception as e2:
            print(f"Error con configuración alternativa: {e2}")
            print("Ejecutando sin HTTPS...")
            app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == '__main__':
    run_https()
