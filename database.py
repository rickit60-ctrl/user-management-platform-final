"""
Configuración y gestión de Base de Datos PostgreSQL
Sistema de Gestión de Usuarios Corporativos
"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from psycopg2.extras import RealDictCursor
from werkzeug.security import generate_password_hash
import os
from dotenv import load_dotenv

load_dotenv()

# Configuración PostgreSQL desde variables de entorno
# Railway proporciona DATABASE_URL automáticamente
if os.getenv('DATABASE_URL'):
    # Railway/Heroku style
    DATABASE_URL = os.getenv('DATABASE_URL')
    # Convertir postgres:// a postgresql:// si es necesario
    if DATABASE_URL.startswith('postgres://'):
        DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
else:
    # Configuración manual
    POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'db')
    POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5432')
    POSTGRES_DB = os.getenv('POSTGRES_DB', 'user_management')
    POSTGRES_USER = os.getenv('POSTGRES_USER', 'postgres')
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'postgres')
    DATABASE_URL = os.getenv('DATABASE_URL',
        f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )

def create_database_if_not_exists():
    """Crear base de datos si no existe (solo para desarrollo local)"""
    # En Railway, la base de datos ya existe
    if os.getenv('RAILWAY_ENVIRONMENT'):
        print("✓ Railway environment detected, skipping database creation")
        return
    
    try:
        # Conectar a PostgreSQL server (base postgres por defecto)
        # Extraer host, port, user, password del DATABASE_URL
        import re
        match = re.match(r'postgresql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)', DATABASE_URL)
        if not match:
            print("⚠️  Cannot parse DATABASE_URL for database creation")
            return
        
        user, password, host, port, dbname = match.groups()
        
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database='postgres'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Verificar si existe
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname='{dbname}'")
        exists = cursor.fetchone()
        
        if not exists:
            cursor.execute(f"CREATE DATABASE {dbname}")
            print(f"✓ Base de datos '{dbname}' creada")
        else:
            print(f"✓ Base de datos '{dbname}' ya existe")
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"⚠️  Advertencia al verificar/crear base de datos: {e}")

def get_db_connection():
    """Obtener conexión a PostgreSQL con soporte para diccionarios"""
    conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    return conn

def init_database():
    """Inicializar todas las tablas"""
    create_database_if_not_exists()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("📊 Creando tablas en PostgreSQL...")
    
    # Tabla de usuarios del sistema
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios_sistema (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            nombre_completo VARCHAR(100) NOT NULL,
            email VARCHAR(100),
            rol VARCHAR(50) NOT NULL,
            activo BOOLEAN DEFAULT TRUE,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ultimo_acceso TIMESTAMP
        )
    ''')
    
    # Tabla de empleados
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS empleados (
            id SERIAL PRIMARY KEY,
            cedula VARCHAR(20) UNIQUE NOT NULL,
            nombre VARCHAR(100) NOT NULL,
            apellido VARCHAR(100) NOT NULL,
            email_personal VARCHAR(100),
            telefono VARCHAR(20),
            departamento VARCHAR(100) NOT NULL,
            puesto VARCHAR(100) NOT NULL,
            fecha_ingreso DATE NOT NULL,
            supervisor_id INTEGER,
            activo BOOLEAN DEFAULT TRUE,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (supervisor_id) REFERENCES usuarios_sistema(id)
        )
    ''')
    
    # Tabla de solicitudes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS solicitudes (
            id SERIAL PRIMARY KEY,
            empleado_id INTEGER NOT NULL,
            tipo_accion VARCHAR(50) NOT NULL,
            estado VARCHAR(50) DEFAULT 'pendiente',
            solicitante_id INTEGER NOT NULL,
            supervisor_aprobador_id INTEGER,
            gerente_aprobador_id INTEGER,
            tecnologia_ejecutor_id INTEGER,
            fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            fecha_aprobacion_supervisor TIMESTAMP,
            fecha_aprobacion_gerente TIMESTAMP,
            fecha_ejecucion TIMESTAMP,
            fecha_cierre TIMESTAMP,
            comentarios TEXT,
            comentarios_supervisor TEXT,
            comentarios_gerente TEXT,
            comentarios_tecnologia TEXT,
            firma_digital_gerente TEXT,
            prioridad VARCHAR(20) DEFAULT 'normal',
            FOREIGN KEY (empleado_id) REFERENCES empleados(id),
            FOREIGN KEY (solicitante_id) REFERENCES usuarios_sistema(id),
            FOREIGN KEY (supervisor_aprobador_id) REFERENCES usuarios_sistema(id),
            FOREIGN KEY (gerente_aprobador_id) REFERENCES usuarios_sistema(id),
            FOREIGN KEY (tecnologia_ejecutor_id) REFERENCES usuarios_sistema(id)
        )
    ''')
    
    # Tabla de accesos solicitados
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accesos_solicitud (
            id SERIAL PRIMARY KEY,
            solicitud_id INTEGER NOT NULL,
            tipo_acceso VARCHAR(100) NOT NULL,
            detalles TEXT,
            aprobado_supervisor BOOLEAN,
            aprobado_gerente BOOLEAN,
            ejecutado BOOLEAN DEFAULT FALSE,
            fecha_ejecucion TIMESTAMP,
            notas_tecnicas TEXT,
            acceso_temporal BOOLEAN DEFAULT FALSE,
            fecha_vencimiento DATE,
            FOREIGN KEY (solicitud_id) REFERENCES solicitudes(id) ON DELETE CASCADE
        )
    ''')
    
    # Tabla de aprobaciones
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS aprobaciones (
            id SERIAL PRIMARY KEY,
            solicitud_id INTEGER NOT NULL,
            usuario_id INTEGER NOT NULL,
            tipo_aprobacion VARCHAR(50) NOT NULL,
            decision VARCHAR(20) NOT NULL,
            comentarios TEXT,
            fecha_decision TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (solicitud_id) REFERENCES solicitudes(id),
            FOREIGN KEY (usuario_id) REFERENCES usuarios_sistema(id)
        )
    ''')
    
    # Tabla de bitácora
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bitacora (
            id SERIAL PRIMARY KEY,
            usuario_id INTEGER NOT NULL,
            accion VARCHAR(100) NOT NULL,
            descripcion TEXT,
            solicitud_id INTEGER,
            fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ip_address VARCHAR(50),
            FOREIGN KEY (usuario_id) REFERENCES usuarios_sistema(id),
            FOREIGN KEY (solicitud_id) REFERENCES solicitudes(id)
        )
    ''')
    
    # Tabla de documentos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documentos (
            id SERIAL PRIMARY KEY,
            solicitud_id INTEGER NOT NULL,
            nombre_archivo VARCHAR(255) NOT NULL,
            ruta_archivo VARCHAR(500) NOT NULL,
            tipo_archivo VARCHAR(50),
            tamano INTEGER,
            fecha_subida TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            subido_por INTEGER NOT NULL,
            FOREIGN KEY (solicitud_id) REFERENCES solicitudes(id),
            FOREIGN KEY (subido_por) REFERENCES usuarios_sistema(id)
        )
    ''')
    
    # Tabla de configuración
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS configuracion (
            id SERIAL PRIMARY KEY,
            clave VARCHAR(100) UNIQUE NOT NULL,
            valor TEXT,
            descripcion TEXT,
            fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Crear índices para optimización
    print("📈 Creando índices...")
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_solicitudes_estado ON solicitudes(estado)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_solicitudes_empleado ON solicitudes(empleado_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_empleados_activo ON empleados(activo)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_bitacora_fecha ON bitacora(fecha_hora DESC)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_accesos_solicitud ON accesos_solicitud(solicitud_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_empleados_cedula ON empleados(cedula)')
    
    conn.commit()
    print("✅ Tablas e índices creados exitosamente")
    
    cursor.close()
    conn.close()

def seed_initial_data():
    """Insertar datos iniciales"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("👥 Insertando usuarios de ejemplo...")
    
    usuarios = [
        ('admin', 'admin123', 'Administrador del Sistema', 'admin@empresa.com', 'Administrador'),
        ('rrhh01', 'rrhh123', 'María González - RRHH', 'rrhh@empresa.com', 'RRHH'),
        ('supervisor01', 'super123', 'Juan Pérez - Supervisor', 'supervisor@empresa.com', 'Supervisor'),
        ('gerente01', 'gerente123', 'Carlos Rodríguez - Gerente', 'gerente@empresa.com', 'Gerente'),
        ('ti01', 'ti123', 'Ana Martínez - TI', 'ti@empresa.com', 'Tecnologia'),
    ]
    
    for username, password, nombre, email, rol in usuarios:
        try:
            cursor.execute('''
                INSERT INTO usuarios_sistema (username, password_hash, nombre_completo, email, rol)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (username) DO NOTHING
            ''', (username, generate_password_hash(password), nombre, email, rol))
        except Exception as e:
            pass  # Usuario ya existe
    
    conn.commit()
    print("✅ Usuarios creados/verificados")
    
    # Configuración inicial
    cursor.execute('''
        INSERT INTO configuracion (clave, valor, descripcion)
        VALUES (%s, %s, %s)
        ON CONFLICT (clave) DO NOTHING
    ''', ('empresa_nombre', 'Mi Empresa S.A.', 'Nombre de la empresa'))
    
    cursor.execute('''
        INSERT INTO configuracion (clave, valor, descripcion)
        VALUES (%s, %s, %s)
        ON CONFLICT (clave) DO NOTHING
    ''', ('smtp_configurado', 'false', 'Indica si SMTP está configurado'))
    
    conn.commit()
    print("✅ Configuración inicial creada")
    
    cursor.close()
    conn.close()

if __name__ == '__main__':
    try:
        print("\n" + "="*70)
        print("  INICIALIZACIÓN DE BASE DE DATOS POSTGRESQL")
        print("="*70 + "\n")
        
        init_database()
        seed_initial_data()
        
        print("\n" + "="*70)
        print("  ✅ BASE DE DATOS INICIALIZADA CORRECTAMENTE")
        print("="*70)
        print(f"\nConexión: postgresql://{POSTGRES_USER}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}")
        print("\nUsuarios disponibles:")
        print("  • admin / admin123 (Administrador)")
        print("  • rrhh01 / rrhh123 (RRHH)")
        print("  • supervisor01 / super123 (Supervisor)")
        print("  • gerente01 / gerente123 (Gerente)")
        print("  • ti01 / ti123 (Tecnología)")
        print("\n⚠️  IMPORTANTE: Cambiar contraseñas en producción")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
