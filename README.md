# 🏢 Sistema de Gestión de Usuarios Corporativos

**Versión 2.1** | Producción Ready | PostgreSQL + Docker + Email

Sistema completo de gestión de solicitudes de accesos para usuarios corporativos con flujo de aprobación multi-nivel, generación de PDFs, notificaciones por correo y reportes en Excel.

---

## 📋 Tabla de Contenidos

- [Características](#-características-principales)
- [Stack Tecnológico](#-stack-tecnológico)
- [Instalación Rápida](#-instalación-rápida)
- [Documentación Detallada](#-documentación-detallada)
- [Arquitectura](#-arquitectura-del-sistema)
- [Usuarios y Roles](#-usuarios-y-roles)
- [Flujo de Trabajo](#-flujo-de-trabajo)
- [Capturas de Pantalla](#-capturas-de-pantalla)
- [Seguridad](#-seguridad)
- [Soporte](#-soporte-y-contribución)

---

## ✨ Características Principales

### 🔐 Autenticación y Autorización
- Sistema de login con sesiones seguras
- 5 roles con permisos específicos: Admin, RRHH, Supervisor, Gerente, Tecnología
- Protección de rutas por rol
- Activación/desactivación de usuarios
- Gestión completa de usuarios del sistema

### 👥 Gestión de Empleados
- CRUD completo de empleados
- Búsqueda y filtrado avanzado
- Historial de solicitudes por empleado
- Información completa: personal, laboral, supervisor
- Estados activo/inactivo

### 📝 Solicitudes de Accesos
- Flujo de aprobación en 3 niveles:
  1. **RRHH** crea la solicitud
  2. **Supervisor** aprueba
  3. **Gerente** aprueba con firma digital
  4. **Tecnología** ejecuta los accesos
- Estados: Pendiente, En Revisión, Aprobado por Supervisor, Aprobado por Gerente, En Ejecución, Ejecutado, Cerrado, Rechazado
- Múltiples tipos de accesos por solicitud
- Comentarios y observaciones en cada etapa
- Prioridades: Normal, Urgente, Crítico
- Historial completo de cambios

### 📄 Generación de PDFs
- PDFs profesionales con formato corporativo
- Información completa de la solicitud
- Tabla de accesos solicitados
- Firmas digitales visuales
- Logos y branding personalizables
- Descarga directa desde la interfaz

### 📧 Sistema de Correo Electrónico
- **NUEVO:** Envío automático de PDFs por email
- Notificaciones a múltiples destinatarios
- Correos HTML profesionales con diseño corporativo
- Adjuntos automáticos de documentos
- Soporte para Gmail, Outlook, Office365, SendGrid
- Panel de configuración y pruebas
- Registro en bitácora de todos los envíos

### 📊 Reportes y Estadísticas
- Dashboard con métricas en tiempo real
- Estadísticas por estado, departamento, período
- Exportación a Excel de:
  - Todas las solicitudes con datos completos
  - Nómina de empleados
  - Bitácora de auditoría
- Formato Excel profesional con colores y estilos
- Filtros por fecha y criterios

### 🔍 Auditoría y Trazabilidad
- Bitácora completa de todas las acciones
- Registro de usuario, fecha, IP y acción realizada
- Búsqueda y filtrado de eventos
- Exportación de auditoría a Excel
- Historial inmutable

### 🎨 Interfaz de Usuario
- Diseño moderno y responsive (Bootstrap 5)
- Optimizado para móviles, tablets y desktop
- Iconos intuitivos (Bootstrap Icons)
- Feedback visual de acciones
- Validaciones en tiempo real
- Modales de confirmación para acciones críticas

---

## 🛠️ Stack Tecnológico

### Backend
```
Python 3.11
├── Flask 3.0.0              # Framework web
├── PostgreSQL 16            # Base de datos empresarial
├── psycopg2-binary 2.9.9    # Conector PostgreSQL
├── Werkzeug 3.0.1           # Seguridad (bcrypt)
├── ReportLab 4.0.7          # Generación de PDFs
├── openpyxl 3.1.2           # Exportación Excel
├── Pillow 10.1.0            # Procesamiento de imágenes
├── python-dotenv 1.0.0      # Variables de entorno
└── smtplib (stdlib)         # Envío de correos
```

### Frontend
```
HTML5 + CSS3 + JavaScript
├── Bootstrap 5.3            # Framework CSS responsive
├── Bootstrap Icons          # Librería de iconos
├── Jinja2                   # Motor de templates
└── JavaScript Vanilla       # Sin dependencias pesadas
```

### DevOps y Producción
```
Docker + Docker Compose      # Contenedores
├── PostgreSQL 16 Alpine     # Base de datos en contenedor
├── Nginx Alpine             # Reverse proxy
├── Gunicorn 21.2.0          # WSGI server (4 workers)
├── systemd                  # Servicio del sistema
├── Let's Encrypt            # Certificados SSL gratuitos
└── UFW                      # Firewall
```

### Herramientas Adicionales
```
pgAdmin 4 (opcional)         # Interfaz gráfica PostgreSQL
pg_dump                      # Backups automáticos
Certbot                      # Gestión SSL
Git                          # Control de versiones
```

---

## 🚀 Instalación Rápida

### Opción 1: Docker (Recomendado) 🐳

**Ideal para:** Producción, portabilidad, facilidad de despliegue

```bash
# 1. Descomprimir proyecto
unzip user_management_platform.zip
cd user_management_platform

# 2. Configurar variables de entorno
cp .env.example .env
nano .env  # Editar: SECRET_KEY, POSTGRES_PASSWORD

# 3. Iniciar servicios (PostgreSQL + App)
docker compose build
docker compose up -d

# 4. Ver logs
docker compose logs -f web

# 5. Acceder
http://localhost:5000
```

**Incluye:**
- PostgreSQL 16 en contenedor
- Aplicación Flask con Gunicorn
- Volúmenes persistentes
- Healthchecks automáticos
- Reinicio automático

### Opción 2: Servidor Linux (Ubuntu/Debian) 🖥️

**Ideal para:** VPS, servidores dedicados, máximo control

```bash
# 1. Conectar al servidor
ssh usuario@tu-servidor

# 2. Copiar archivos y ejecutar script
cd user_management_platform
chmod +x install_server_postgres.sh
sudo ./install_server_postgres.sh

# 3. Esperar 5-10 minutos
# El script instala: PostgreSQL, Nginx, Python, dependencias

# 4. Acceder
http://IP-del-servidor
```

**El script configura:**
- PostgreSQL 16
- Nginx como reverse proxy
- Gunicorn con systemd
- Firewall UFW
- Logs centralizados

### Opción 3: Desarrollo Local 💻

**Ideal para:** Desarrollo, pruebas, demos

```bash
# 1. Instalar PostgreSQL localmente
sudo apt-get install postgresql postgresql-contrib  # Ubuntu/Debian
brew install postgresql  # Mac

# 2. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar .env
cp .env.example .env
nano .env  # Configurar POSTGRES_HOST=localhost

# 5. Inicializar base de datos
python database.py

# 6. Ejecutar aplicación
python app.py

# 7. Acceder
http://127.0.0.1:5000
```

---

## 📚 Documentación Detallada

### Guías Principales

| Documento | Descripción | Contenido |
|-----------|-------------|-----------|
| **[README.md](README.md)** | Este archivo | Documentación general |
| **[DOCKER.md](DOCKER.md)** | Guía de Docker | 50+ comandos, troubleshooting completo |
| **[SERVER.md](SERVER.md)** | Instalación en servidor | Paso a paso Ubuntu/Debian |
| **[POSTGRESQL.md](POSTGRESQL.md)** | Base de datos | Administración, backups, queries |
| **[EMAIL.md](EMAIL.md)** | Sistema de correos | Configuración SMTP, proveedores |

### Guías en PDF

| PDF | Descripción |
|-----|-------------|
| **GUIA_DESPLIEGUE.pdf** | Comparación de opciones de instalación |
| **GUIA_POSTGRESQL.pdf** | Guía visual de PostgreSQL |
| **GUIA_EMAIL.pdf** | Configuración paso a paso de correos |
| **NUEVAS_FUNCIONALIDADES.pdf** | Excel export, activar/desactivar usuarios |
| **DOCUMENTACION_COMPLETA.pdf** | Documentación técnica completa |

### Documentación Técnica

```
docs/
├── README.md                    # Este archivo
├── DOCKER.md                    # Docker & Docker Compose
├── SERVER.md                    # Instalación en servidor
├── POSTGRESQL.md                # PostgreSQL completo
├── EMAIL.md                     # Sistema de correos
├── GUIA_DESPLIEGUE.pdf         # Guía visual de despliegue
├── GUIA_POSTGRESQL.pdf         # Guía visual PostgreSQL
├── GUIA_EMAIL.pdf              # Guía visual de email
├── NUEVAS_FUNCIONALIDADES.pdf  # Últimas características
└── DOCUMENTACION_COMPLETA.pdf  # Documentación técnica completa
```

---

## 🏗️ Arquitectura del Sistema

### Diagrama de Arquitectura

```
┌─────────────────────────────────────────┐
│         USUARIO (Browser)               │
│       HTML5 + CSS3 + JavaScript         │
└──────────────┬──────────────────────────┘
               │ HTTPS (SSL/TLS)
┌──────────────▼──────────────────────────┐
│            Nginx                        │
│    • Reverse Proxy                      │
│    • SSL Termination                    │
│    • Static Files Cache                 │
│    • Gzip Compression                   │
└──────────────┬──────────────────────────┘
               │ HTTP
┌──────────────▼──────────────────────────┐
│        Gunicorn (WSGI)                  │
│    • 4 Workers                          │
│    • Load Balancing                     │
│    • Process Management                 │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│      Flask Application                  │
│  ┌────────────────────────────────────┐ │
│  │ Routes & Controllers               │ │
│  │ • Authentication & Authorization   │ │
│  │ • Business Logic                   │ │
│  │ • Session Management               │ │
│  └────────────────────────────────────┘ │
│  ┌────────────────────────────────────┐ │
│  │ Services                           │ │
│  │ • PDF Generation (ReportLab)       │ │
│  │ • Excel Export (openpyxl)          │ │
│  │ • Email Service (SMTP)             │ │
│  │ • Security (Werkzeug/bcrypt)       │ │
│  └────────────────────────────────────┘ │
│  ┌────────────────────────────────────┐ │
│  │ Models                             │ │
│  │ • Empleado                         │ │
│  │ • Solicitud                        │ │
│  │ • Acceso                           │ │
│  │ • Usuario Sistema                  │ │
│  └────────────────────────────────────┘ │
└──────────────┬──────────────────────────┘
               │ SQL Queries
┌──────────────▼──────────────────────────┐
│       PostgreSQL 16                     │
│  • usuarios_sistema (5 roles)           │
│  • empleados (con supervisor)           │
│  • solicitudes (flujo aprobación)       │
│  • accesos_solicitud (múltiples)        │
│  • aprobaciones (historial)             │
│  • bitacora (auditoría)                 │
│  • documentos (archivos)                │
│  • configuracion (sistema)              │
└─────────────────────────────────────────┘
```

### Patrón MVC

```
user_management_platform/
├── app.py                    # Controllers (Rutas)
├── models/                   # Models (Lógica de datos)
│   ├── empleado.py
│   ├── solicitud.py
│   ├── acceso.py
│   └── utils.py
├── templates/                # Views (Interfaz)
│   ├── base.html
│   ├── auth/
│   ├── dashboard/
│   ├── empleados/
│   ├── solicitudes/
│   └── reportes/
├── static/                   # Assets
│   ├── css/
│   ├── js/
│   └── uploads/
├── database.py               # Database Layer
└── email_service.py          # Email Service
```

---

## 👥 Usuarios y Roles

### Usuarios por Defecto

| Usuario | Contraseña | Rol | Permisos |
|---------|------------|-----|----------|
| **admin** | admin123 | Administrador | Todos los permisos, gestión de usuarios |
| **rrhh01** | rrhh123 | RRHH | Crear solicitudes, gestionar empleados |
| **supervisor01** | super123 | Supervisor | Aprobar solicitudes de su área |
| **gerente01** | gerente123 | Gerente | Aprobación final con firma |
| **ti01** | ti123 | Tecnología | Ejecutar accesos, cerrar tickets |

⚠️ **IMPORTANTE:** Cambiar todas las contraseñas en el primer login

### Matriz de Permisos

| Funcionalidad | Admin | RRHH | Supervisor | Gerente | Tecnología |
|--------------|-------|------|------------|---------|------------|
| Ver dashboard | ✅ | ✅ | ✅ | ✅ | ✅ |
| Crear empleados | ✅ | ✅ | ❌ | ❌ | ❌ |
| Editar empleados | ✅ | ✅ | ❌ | ❌ | ❌ |
| Crear solicitudes | ✅ | ✅ | ❌ | ❌ | ❌ |
| Aprobar (Supervisor) | ✅ | ❌ | ✅ | ❌ | ❌ |
| Aprobar (Gerente) | ✅ | ❌ | ❌ | ✅ | ❌ |
| Ejecutar accesos | ✅ | ❌ | ❌ | ❌ | ✅ |
| Ver reportes | ✅ | ✅ | ✅ | ✅ | ✅ |
| Exportar Excel | ✅ | ✅ | ✅ | ✅ | ✅ |
| Ver bitácora | ✅ | ❌ | ❌ | ❌ | ❌ |
| Gestionar usuarios | ✅ | ❌ | ❌ | ❌ | ❌ |
| Enviar correos | ✅ | ✅ | ✅ | ✅ | ✅ |

---

## 🔄 Flujo de Trabajo

### Proceso Completo de una Solicitud

```
1. CREACIÓN (RRHH)
   ↓
   • RRHH crea solicitud para un empleado
   • Selecciona accesos necesarios
   • Asigna supervisor
   • Estado: "Pendiente"
   ↓
2. REVISIÓN SUPERVISOR
   ↓
   • Supervisor recibe notificación
   • Revisa y comenta
   • Aprueba o Rechaza
   • Estado: "Aprobado por Supervisor" o "Rechazado"
   ↓
3. APROBACIÓN GERENTE
   ↓
   • Gerente revisa solicitud
   • Firma digitalmente
   • Aprueba o Rechaza
   • Estado: "Aprobado por Gerente"
   ↓
4. EJECUCIÓN (TI)
   ↓
   • TI recibe solicitud aprobada
   • Ejecuta cada acceso
   • Marca como completados
   • Agrega notas técnicas
   • Estado: "En Ejecución" → "Ejecutado"
   ↓
5. CIERRE
   ↓
   • Sistema o TI cierra solicitud
   • Genera PDF final
   • Envía notificaciones por email
   • Estado: "Cerrado"
   ↓
6. AUDITORÍA
   ↓
   • Toda la trazabilidad queda en bitácora
   • PDF disponible para descarga
   • Historial inmutable
```

### Estados de Solicitud

```
pendiente           → Creada, esperando revisión
en_revision         → Supervisor está revisando
aprobado_supervisor → Supervisor aprobó
aprobado_gerente    → Gerente aprobó (listo para TI)
en_ejecucion        → TI ejecutando accesos
ejecutado           → Todos los accesos completados
cerrado             → Finalizado completamente
rechazado           → Rechazado en cualquier etapa
```

---

## 📸 Capturas de Pantalla

### Dashboard Principal
```
┌────────────────────────────────────────────────┐
│ 📊 Dashboard                         [Usuario] │
├────────────────────────────────────────────────┤
│                                                │
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐     │
│  │ 45   │  │ 12   │  │ 8    │  │ 25   │     │
│  │Total │  │Pend. │  │Aprob.│  │Ejec. │     │
│  └──────┘  └──────┘  └──────┘  └──────┘     │
│                                                │
│  📈 Solicitudes por Estado                    │
│  ▓▓▓▓▓░░░░░ Pendiente (12)                   │
│  ▓▓▓░░░░░░░ En Revisión (8)                  │
│  ▓▓▓▓▓▓▓░░░ Ejecutado (25)                   │
│                                                │
│  📋 Últimas Solicitudes                       │
│  • #123 Juan Pérez - Pendiente               │
│  • #122 María González - Ejecutado           │
│  • #121 Carlos Ruiz - Aprobado               │
└────────────────────────────────────────────────┘
```

### Detalle de Solicitud
```
┌────────────────────────────────────────────────┐
│ 📄 Solicitud #123               [PDF] [Email] │
├────────────────────────────────────────────────┤
│ Empleado: Juan Pérez                          │
│ Departamento: TI                              │
│ Estado: 🟡 Aprobado por Supervisor            │
│                                                │
│ Accesos Solicitados:                          │
│ ✅ Sistema ERP - Módulo Ventas               │
│ ✅ VPN Corporativa                           │
│ ⏳ Email Corporativo                         │
│                                                │
│ Timeline:                                      │
│ • 05/01 10:00 - Creado por rrhh01            │
│ • 05/01 11:30 - Aprobado por supervisor01    │
│ • 05/01 14:00 - Pendiente gerente            │
└────────────────────────────────────────────────┘
```

---

## 🔒 Seguridad

### Características de Seguridad

✅ **Autenticación**
- Contraseñas hasheadas con bcrypt (Werkzeug)
- Sesiones seguras con cookies HTTPOnly
- Protección contra fuerza bruta
- Timeout de sesión configurable

✅ **Autorización**
- Control de acceso basado en roles (RBAC)
- Decoradores @role_required
- Validación de permisos en cada ruta
- Prevención de escalada de privilegios

✅ **Base de Datos**
- Queries parametrizadas (prevención SQL Injection)
- Conexiones seguras a PostgreSQL
- Credenciales en variables de entorno
- Backups automáticos encriptados

✅ **Comunicaciones**
- HTTPS obligatorio en producción (Let's Encrypt)
- TLS/SSL para SMTP
- Encriptación de datos en tránsito
- Headers de seguridad (Nginx)

✅ **Archivos**
- Validación de tipos de archivo
- Límites de tamaño (16MB)
- Almacenamiento aislado
- Prevención de path traversal

✅ **Auditoría**
- Log completo de todas las acciones
- Registro de IP y timestamp
- Bitácora inmutable
- Trazabilidad completa

### Mejores Prácticas Implementadas

```python
# Contraseñas
- Bcrypt con salt automático
- Mínimo 8 caracteres
- Requieren cambio en primer login

# Variables de entorno (.env)
SECRET_KEY=<generada aleatoriamente 32 bytes>
POSTGRES_PASSWORD=<contraseña fuerte>
SMTP_PASSWORD=<contraseña de aplicación>

# Permisos de archivos
chmod 600 .env
chmod 755 /app
chmod 750 /app/data

# Firewall (UFW)
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP
ufw allow 443/tcp   # HTTPS
ufw deny 5432/tcp   # PostgreSQL (solo local)
```

---

## ⚙️ Configuración

### Variables de Entorno (.env)

```env
# Flask
FLASK_ENV=production
SECRET_KEY=<generar con: python generate_secret_key.py>

# PostgreSQL
POSTGRES_HOST=db              # 'localhost' para desarrollo
POSTGRES_PORT=5432
POSTGRES_DB=user_management
POSTGRES_USER=postgres
POSTGRES_PASSWORD=<contraseña-super-segura>

# SMTP (Correo Electrónico)
SMTP_ENABLED=true             # false para deshabilitar
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=notificaciones@empresa.com
SMTP_PASSWORD=<contraseña-de-aplicacion>
SMTP_FROM=notificaciones@empresa.com

# Empresa
EMPRESA_NOMBRE=Mi Empresa S.A.

# Servidor
HOST=0.0.0.0
PORT=5000
WORKERS=4
MAX_CONTENT_LENGTH=16777216
```

### Generar SECRET_KEY

```bash
python generate_secret_key.py
# Output: 8a9b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f
```

---

## 🔧 Comandos Útiles

### Docker

```bash
# Iniciar
docker compose up -d

# Ver logs
docker compose logs -f web
docker compose logs -f db

# Reiniciar
docker compose restart

# Detener
docker compose down

# Backup PostgreSQL
docker compose exec db pg_dump -U postgres user_management > backup.sql

# Entrar al contenedor
docker compose exec web bash
docker compose exec db psql -U postgres -d user_management

# Ver recursos
docker stats
```

### Servidor (systemd)

```bash
# Estado
sudo systemctl status user_management

# Iniciar
sudo systemctl start user_management

# Detener
sudo systemctl stop user_management

# Reiniciar
sudo systemctl restart user_management

# Ver logs
sudo journalctl -u user_management -f
sudo tail -f /var/log/user_management/error.log
```

### PostgreSQL

```bash
# Conectar
psql -U postgres -d user_management

# Backup
pg_dump -U postgres user_management > backup_$(date +%Y%m%d).sql

# Restaurar
psql -U postgres user_management < backup.sql

# Queries útiles
SELECT * FROM usuarios_sistema;
SELECT estado, COUNT(*) FROM solicitudes GROUP BY estado;
SELECT pg_size_pretty(pg_database_size('user_management'));
```

---

## 📊 Base de Datos

### Esquema Principal

```sql
-- 8 Tablas principales

usuarios_sistema          # Usuarios del sistema (login)
├── id
├── username (unique)
├── password_hash
├── rol (Admin, RRHH, Supervisor, Gerente, Tecnologia)
└── activo

empleados                 # Empleados de la empresa
├── id
├── cedula (unique)
├── nombre, apellido
├── departamento, puesto
├── supervisor_id (FK)
└── activo

solicitudes              # Solicitudes de accesos
├── id
├── empleado_id (FK)
├── tipo_accion
├── estado
├── solicitante_id (FK)
├── supervisor_aprobador_id (FK)
├── gerente_aprobador_id (FK)
├── tecnologia_ejecutor_id (FK)
└── fechas de cada etapa

accesos_solicitud        # Accesos específicos de cada solicitud
├── id
├── solicitud_id (FK)
├── tipo_acceso
├── aprobado_supervisor
├── aprobado_gerente
└── ejecutado

aprobaciones             # Historial de aprobaciones
├── id
├── solicitud_id (FK)
├── usuario_id (FK)
├── tipo_aprobacion
└── decision

bitacora                 # Auditoría de acciones
├── id
├── usuario_id (FK)
├── accion
├── descripcion
└── fecha_hora

documentos               # Archivos adjuntos
├── id
├── solicitud_id (FK)
├── nombre_archivo
└── ruta_archivo

configuracion            # Configuración del sistema
├── id
├── clave
├── valor
└── descripcion
```

### Índices Optimizados

```sql
-- Índices para performance
CREATE INDEX idx_solicitudes_estado ON solicitudes(estado);
CREATE INDEX idx_solicitudes_empleado ON solicitudes(empleado_id);
CREATE INDEX idx_empleados_activo ON empleados(activo);
CREATE INDEX idx_bitacora_fecha ON bitacora(fecha_hora DESC);
CREATE INDEX idx_accesos_solicitud ON accesos_solicitud(solicitud_id);
CREATE INDEX idx_empleados_cedula ON empleados(cedula);
```

---

## 🧪 Testing

### Probar Configuración

```bash
# 1. Verificar PostgreSQL
docker compose exec db psql -U postgres -c "SELECT version();"

# 2. Verificar aplicación
curl http://localhost:5000

# 3. Probar email (desde interfaz)
Admin → Usuarios → Configuración SMTP → Enviar Prueba

# 4. Generar PDF
Abrir solicitud cerrada → Descargar PDF

# 5. Exportar Excel
Reportes → Exportar → Descargar
```

### Usuarios de Prueba

Todos los usuarios usan contraseña temporal que debe cambiarse:
- admin / admin123
- rrhh01 / rrhh123
- supervisor01 / super123
- gerente01 / gerente123
- ti01 / ti123

---

## 🚀 Deployment en Producción

### Checklist Pre-Producción

- [ ] Cambiar SECRET_KEY en .env
- [ ] Cambiar contraseñas de todos los usuarios
- [ ] Cambiar POSTGRES_PASSWORD
- [ ] Configurar SMTP (si se usa)
- [ ] Configurar dominio en DNS
- [ ] Instalar certificado SSL (Let's Encrypt)
- [ ] Configurar firewall (UFW)
- [ ] Configurar backups automáticos
- [ ] Probar todas las funcionalidades
- [ ] Revisar logs de errores
- [ ] Configurar monitoreo (opcional)

### Instalar SSL

```bash
# Let's Encrypt (Gratis)
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d tu-dominio.com

# Renovación automática (ya configurada)
sudo certbot renew --dry-run
```

### Backups Automáticos

```bash
# Agregar a crontab
crontab -e

# Backup diario a las 2 AM
0 2 * * * pg_dump -U postgres user_management > /backups/db_$(date +\%Y\%m\%d).sql

# Limpiar backups antiguos (>30 días)
0 3 * * * find /backups -name "db_*.sql" -mtime +30 -delete
```

---

## 🔄 Actualización

### Actualizar la Aplicación

```bash
# 1. Backup
docker compose exec db pg_dump -U postgres user_management > backup_pre_update.sql

# 2. Descargar nueva versión
unzip user_management_platform_v2.2.zip

# 3. Docker: Reconstruir
docker compose down
docker compose build
docker compose up -d

# 4. Servidor: Actualizar y reiniciar
sudo systemctl stop user_management
# Copiar nuevos archivos
sudo systemctl start user_management

# 5. Verificar logs
docker compose logs -f  # Docker
sudo journalctl -u user_management -f  # Servidor
```

---

## 🐛 Troubleshooting

### Problemas Comunes

| Problema | Solución |
|----------|----------|
| No puedo acceder | Verificar que el servicio esté corriendo |
| Error de conexión PostgreSQL | Verificar credenciales en .env |
| No llegan correos | Revisar configuración SMTP y spam |
| Error 502 Bad Gateway | Verificar Gunicorn: `systemctl status user_management` |
| PDF no se genera | Verificar permisos de /app/static/uploads |
| Excel no descarga | Verificar que openpyxl esté instalado |

### Ver Logs

```bash
# Docker
docker compose logs -f web         # App
docker compose logs -f db          # PostgreSQL

# Servidor
sudo journalctl -u user_management -f              # systemd
sudo tail -f /var/log/user_management/error.log    # App logs
sudo tail -f /var/log/nginx/error.log              # Nginx
```

---

## 📞 Soporte y Contribución

### Reportar Bugs

Si encuentras un bug:
1. Verificar que no exista ya en GitHub Issues
2. Incluir:
   - Descripción del problema
   - Pasos para reproducir
   - Logs relevantes
   - Versión del sistema

### Mejoras y Sugerencias

Para solicitar nuevas funcionalidades:
1. Abrir un GitHub Issue
2. Describir la funcionalidad deseada
3. Explicar el caso de uso

### Contribuir

```bash
# 1. Fork del repositorio
# 2. Crear rama
git checkout -b feature/nueva-funcionalidad

# 3. Hacer cambios y commit
git commit -m "feat: agregar nueva funcionalidad"

# 4. Push y crear Pull Request
git push origin feature/nueva-funcionalidad
```

---

## 📄 Licencia

Este proyecto está bajo licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 🙏 Agradecimientos

- **Flask** - Framework web minimalista y poderoso
- **PostgreSQL** - Base de datos más avanzada del mundo
- **Bootstrap** - Framework CSS que facilita el desarrollo
- **ReportLab** - Generación de PDFs de alta calidad
- **Docker** - Simplificando el despliegue

---

## 📈 Roadmap

### v2.2 (Próxima)
- [ ] API RESTful completa
- [ ] Autenticación con JWT
- [ ] Integración con Active Directory / LDAP
- [ ] Módulo de reportes avanzados
- [ ] Dashboard de métricas en tiempo real

### v3.0 (Futuro)
- [ ] Aplicación móvil (React Native)
- [ ] Notificaciones push
- [ ] Firma digital con certificados
- [ ] Integraciones: Slack, Teams, Jira
- [ ] Machine Learning para predicción de carga

---

## 📞 Contacto

- **Documentación:** Este archivo + 5 guías .md + 5 PDFs
- **Repositorio:** GitHub (próximamente)
- **Email:** soporte@empresa.com

---

<div align="center">

**Sistema de Gestión de Usuarios Corporativos v2.1**

🏢 Producción Ready | 🐘 PostgreSQL | 🐳 Docker | 📧 Email

*Desarrollado con ❤️ para empresas que valoran la eficiencia*

</div>

---

**Última actualización:** Enero 2026

## 📋 Descripción

Plataforma web completa para la gestión del ciclo de vida de usuarios corporativos, incluyendo creación, modificación y desactivación de accesos. Digitaliza el proceso de aprobaciones que tradicionalmente se hacía en papel y correo electrónico.

## ✨ Características Principales

### Flujo de Trabajo Automatizado
1. **RRHH** registra al empleado y crea la solicitud de accesos
2. **Supervisor** revisa y aprueba/rechaza accesos específicos
3. **Gerente** da la aprobación final con firma digital
4. **TI** ejecuta los accesos y marca como completados
5. Sistema cierra automáticamente y notifica a todas las partes

### Funcionalidades Clave
- ✅ Sistema de roles (RRHH, Supervisor, Gerente, TI, Administrador)
- ✅ Dashboard personalizado según rol
- ✅ Gestión completa de empleados
- ✅ Creación de solicitudes con múltiples accesos
- ✅ Flujo de aprobaciones multinivel
- ✅ Checklist técnico para TI
- ✅ Generación de PDFs de solicitudes
- ✅ Bitácora de auditoría completa
- ✅ Sistema de notificaciones (simulado)
- ✅ Accesos temporales con fecha de vencimiento
- ✅ Reportes y estadísticas
- ✅ Interfaz profesional y responsive

### Tipos de Accesos Soportados
- Red de Cómputos
- Correo Electrónico
- Internet (Full / Limitado)
- VPN
- Sistemas internos (DBS, CODA, SIS Web, SAP)
- Impresoras
- Carpetas compartidas
- Licencias de software
- Otros (personalizable)

## 🚀 Instalación y Ejecución

### Opción 1: Instalación Local (Desarrollo)

Ideal para pruebas y desarrollo local.

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Paso 1: Descomprimir el Proyecto
```bash
unzip user_management_platform.zip
cd user_management_platform
```

### Paso 2: Crear Entorno Virtual (Recomendado)
```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar Dependencias
```bash
pip install -r requirements.txt
```

### Paso 4: Inicializar la Base de Datos
```bash
python database.py
```

### Paso 5: Ejecutar la Aplicación
```bash
python app.py
```

### Paso 6: Acceder al Sistema
Abrir navegador en: **http://127.0.0.1:5000**

---

### Opción 2: Despliegue con Docker 🐳

**Recomendado para producción y portabilidad.**

```bash
# 1. Configurar variables de entorno
cp .env.example .env
nano .env  # Cambiar SECRET_KEY

# 2. Construir y ejecutar
docker compose build
docker compose up -d

# 3. Acceder
http://localhost:5000
```

**Ver documentación completa:** [`DOCKER.md`](DOCKER.md)

---

### Opción 3: Instalación en Servidor 🖥️

**Para producción en Ubuntu/Debian con Nginx y Systemd.**

#### Instalación Automática:

```bash
# Ejecutar script de instalación
sudo chmod +x install_server.sh
sudo ./install_server.sh
```

#### Instalación Manual:

Ver guía completa en [`SERVER.md`](SERVER.md)

**Características:**
- ✅ Nginx como reverse proxy
- ✅ Gunicorn con múltiples workers
- ✅ Systemd service
- ✅ SSL/HTTPS con Let's Encrypt
- ✅ Logs centralizados
- ✅ Backups automáticos

---

## 👥 Usuarios de Prueba

La aplicación viene con usuarios preconfigurados para cada rol:

| Usuario | Contraseña | Rol | Permisos |
|---------|-----------|-----|----------|
| admin | admin123 | Administrador | Acceso completo al sistema |
| rrhh01 | rrhh123 | RRHH | Crear empleados y solicitudes |
| supervisor01 | super123 | Supervisor | Aprobar solicitudes (primera fase) |
| gerente01 | gerente123 | Gerente | Aprobación final de solicitudes |
| ti01 | ti123 | Tecnología | Ejecutar accesos aprobados |

## 📁 Estructura del Proyecto

```
user_management_platform/
│
├── app.py                      # Aplicación Flask principal
├── database.py                 # Configuración de base de datos
├── requirements.txt            # Dependencias del proyecto
├── README.md                   # Este archivo
│
├── models/                     # Modelos de datos
│   ├── solicitud.py           # Modelo de solicitudes
│   ├── empleado.py            # Modelo de empleados
│   ├── acceso.py              # Modelo de accesos
│   └── utils.py               # Utilidades (PDF, bitácora, notificaciones)
│
├── templates/                  # Plantillas HTML
│   ├── base.html              # Plantilla base
│   ├── auth/                  # Autenticación
│   │   └── login.html
│   ├── dashboard/             # Dashboard
│   │   ├── index.html
│   │   └── admin_usuarios.html
│   ├── solicitudes/           # Solicitudes
│   │   ├── lista.html
│   │   ├── nueva.html
│   │   └── detalle.html
│   ├── empleados/             # Empleados
│   │   ├── lista.html
│   │   ├── nuevo.html
│   │   ├── editar.html
│   │   └── detalle.html
│   └── reportes/              # Reportes
│       ├── index.html
│       ├── estadisticas.html
│       └── bitacora.html
│
└── static/                     # Archivos estáticos
    ├── css/                   # Estilos personalizados
    ├── js/                    # JavaScript personalizado
    └── uploads/               # Archivos subidos

user_management.db              # Base de datos SQLite (se crea automáticamente)
```

## 🔄 Flujo de Uso Típico

### 1. Crear un Nuevo Empleado (RRHH)
1. Iniciar sesión como `rrhh01`
2. Ir a **Empleados** → **Nuevo Empleado**
3. Completar datos del empleado
4. Guardar

### 2. Crear Solicitud de Accesos (RRHH/Supervisor)
1. Ir a **Solicitudes** → **Nueva Solicitud**
2. Seleccionar empleado
3. Elegir tipo de acción (creación/modificación/desactivación)
4. Marcar accesos necesarios
5. Agregar comentarios
6. Crear solicitud

### 3. Aprobar como Supervisor
1. Iniciar sesión como `supervisor01`
2. Ver solicitudes pendientes en Dashboard
3. Abrir solicitud
4. Revisar y aprobar/rechazar cada acceso
5. Agregar comentarios
6. Enviar a Gerencia

### 4. Aprobar como Gerente
1. Iniciar sesión como `gerente01`
2. Ver solicitudes en estado "Aprobado por Supervisor"
3. Revisar y dar aprobación final
4. Enviar a TI

### 5. Ejecutar Accesos (TI)
1. Iniciar sesión como `ti01`
2. Ver solicitudes aprobadas
3. Marcar cada acceso como ejecutado
4. Agregar notas técnicas
5. Sistema cierra automáticamente

### 6. Generar PDF
1. En cualquier solicitud cerrada
2. Click en botón "Descargar PDF"
3. Se genera PDF con toda la información y firmas

## 🗃️ Base de Datos

### Tablas Principales

- **usuarios_sistema**: Usuarios que acceden al sistema
- **empleados**: Empleados de la empresa
- **solicitudes**: Solicitudes de accesos
- **accesos_solicitud**: Accesos específicos de cada solicitud
- **aprobaciones**: Historial de aprobaciones
- **bitacora**: Registro de auditoría
- **documentos**: Archivos adjuntos
- **configuracion**: Configuración del sistema

## 🔐 Seguridad

- Contraseñas hasheadas con Werkzeug
- Autenticación basada en sesiones
- Control de acceso por roles
- Bitácora completa de auditoría
- Validación de datos en backend
- Protección contra inyección SQL (parametrización)

## 📊 Reportes y Auditoría

### Estadísticas Disponibles
- Total de solicitudes
- Solicitudes por estado
- Solicitudes por tipo de acción
- Tiempo promedio de aprobación
- Tendencias mensuales

### Bitácora de Auditoría
Registra automáticamente:
- Inicios de sesión
- Creación de solicitudes
- Aprobaciones y rechazos
- Modificaciones de empleados
- Ejecución de accesos
- Todas las acciones críticas

## 🔧 Configuración Avanzada

### Configurar SMTP para Notificaciones Reales

Editar el archivo `models/utils.py` en la clase `Notificaciones`:

```python
import smtplib
from email.mime.text import MIMEText

def enviar_notificacion(destinatario, asunto, mensaje):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    smtp_user = "tu-email@gmail.com"
    smtp_password = "tu-contraseña-app"
    
    msg = MIMEText(mensaje)
    msg['Subject'] = asunto
    msg['From'] = smtp_user
    msg['To'] = destinatario
    
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_password)
        server.send_message(msg)
```

### Personalizar Logo de la Empresa

Colocar logo en: `static/img/logo.png`

Actualizar en la base de datos:
```sql
UPDATE configuracion SET valor = '/static/img/logo.png' WHERE clave = 'logo_url';
```

## 🚀 Despliegue en Producción

### 📋 Checklist de Producción

Antes de desplegar en producción:

- [ ] Cambiar `SECRET_KEY` en `.env` (usar `python generate_secret_key.py`)
- [ ] Cambiar contraseñas de usuarios por defecto
- [ ] Configurar HTTPS/SSL (Let's Encrypt recomendado)
- [ ] Configurar firewall (UFW)
- [ ] Configurar backups automáticos
- [ ] Configurar SMTP para notificaciones reales
- [ ] Configurar dominio y DNS
- [ ] Revisar y ajustar configuración de seguridad

### 🐳 Despliegue con Docker

**Recomendado para:** Contenedores, microservicios, fácil escalabilidad

```bash
# Producción con Docker Compose
docker compose -f docker-compose.yml up -d

# Con Nginx incluido
# Editar docker-compose.yml y descomentar sección nginx
docker compose up -d
```

**Documentación completa:** [`DOCKER.md`](DOCKER.md)

**Ventajas:**
- ✅ Portabilidad total
- ✅ Fácil replicación
- ✅ Aislamiento de dependencias
- ✅ Rollback rápido

### 🖥️ Despliegue en Servidor Linux

**Recomendado para:** VPS, servidores dedicados, control total

```bash
# Instalación automática en Ubuntu/Debian
sudo ./install_server.sh
```

**Documentación completa:** [`SERVER.md`](SERVER.md)

**Ventajas:**
- ✅ Máximo rendimiento
- ✅ Control total del sistema
- ✅ Integración con systemd
- ✅ Menor overhead

### ☁️ Despliegue en Cloud

#### AWS EC2

```bash
# 1. Lanzar instancia Ubuntu 22.04
# 2. Conectar vía SSH
ssh -i tu-clave.pem ubuntu@ec2-ip

# 3. Opción Docker
curl -fsSL https://get.docker.com | sh
git clone tu-repo
cd user_management_platform
docker compose up -d

# O Opción Servidor
sudo ./install_server.sh
```

#### Google Cloud Platform

```bash
# Crear VM y conectar
gcloud compute ssh tu-instancia

# Desplegar con Docker o script
```

#### DigitalOcean

```bash
# Crear Droplet Ubuntu
# Usar One-Click Apps: Docker
# O instalar manualmente con install_server.sh
```

### 🔒 SSL/HTTPS

#### Con Let's Encrypt (Gratis)

```bash
# Si usaste install_server.sh:
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d tu-dominio.com

# Si usas Docker con Nginx en host:
sudo certbot --nginx -d tu-dominio.com
```

#### Renovación Automática

```bash
# Probar renovación
sudo certbot renew --dry-run

# Crontab ya configurado automáticamente
```

### 📊 Monitoreo en Producción

```bash
# Ver logs en Docker
docker compose logs -f web

# Ver logs en servidor
sudo journalctl -u user_management -f
sudo tail -f /var/log/user_management/error.log

# Monitoreo de recursos
htop
docker stats  # Si usas Docker
```

### 💾 Backups en Producción

#### Docker

```bash
# Backup automático diario (crontab)
0 2 * * * docker compose exec -T web cp /app/data/user_management.db /app/data/backup_$(date +\%Y\%m\%d).db

# Backup manual
docker compose exec web cp /app/data/user_management.db /app/data/backup.db
docker cp user_management_app:/app/data/backup.db ./
```

#### Servidor

```bash
# Backup automático (ya configurado en install_server.sh)
# Backups se guardan en /var/backups/

# Backup manual
sudo cp /var/www/user_management_platform/data/user_management.db ~/backup.db
```

### 🔐 Seguridad en Producción

```bash
# Configurar firewall
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# Fail2ban (protección contra ataques)
sudo apt-get install fail2ban
sudo systemctl enable fail2ban

# Actualizaciones automáticas
sudo apt-get install unattended-upgrades
```

### 🌐 Configuración de Dominio

1. Apuntar dominio a IP del servidor (DNS A record)
2. Esperar propagación DNS (5-30 minutos)
3. Configurar SSL con Let's Encrypt
4. Actualizar configuración de Nginx con dominio

### 📈 Escalabilidad

#### Horizontal (Múltiples Instancias)

```bash
# Load balancer (Nginx) -> Múltiples contenedores
# Usar docker compose scale
docker compose up -d --scale web=3
```

#### Vertical (Más Recursos)

```bash
# Aumentar workers de Gunicorn
# Editar docker-compose.yml o systemd service
--workers 8  # Ajustar según CPU
```

---

## 🔮 Funcionalidades Futuras

- [ ] Integración con Active Directory
- [ ] Sincronización con Office 365
- [ ] Autenticación de dos factores (2FA)
- [ ] Exportación de reportes a Excel
- [ ] Dashboard con gráficos interactivos
- [ ] Notificaciones en tiempo real (WebSockets)
- [ ] API REST completa
- [ ] Aplicación móvil
- [ ] Integración con sistemas de ticketing
- [ ] Flujos de trabajo personalizables

## 🐛 Solución de Problemas

### Error: "No module named 'flask'"
```bash
pip install -r requirements.txt
```

### Error: "Database is locked"
- Cerrar todas las instancias de la aplicación
- Eliminar `user_management.db`
- Ejecutar `python database.py` nuevamente

### No aparecen usuarios de prueba
```bash
python database.py
```

### Puerto 5000 en uso
Cambiar puerto en `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8000)
```

## 📞 Soporte

Para reportar bugs o sugerir mejoras, crear un issue en el repositorio del proyecto.

## 📄 Licencia

Este proyecto está licenciado bajo MIT License - ver el archivo LICENSE para detalles.

## 👨‍💻 Desarrollado con

- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Base de Datos**: SQLite
- **PDFs**: ReportLab
- **Tipografías**: Outfit, JetBrains Mono

---

**¡Gracias por usar el Sistema de Gestión de Usuarios Corporativos!** 🚀
