# 🐘 PostgreSQL - Base de Datos de Producción

Este proyecto usa **PostgreSQL** como base de datos, diseñado para entornos de producción con alto rendimiento y confiabilidad.

## 🎯 ¿Por Qué PostgreSQL?

### Ventajas sobre SQLite

| Característica | SQLite | PostgreSQL |
|---------------|--------|------------|
| Concurrencia | ⚠️ Limitada | ✅ Excelente |
| Usuarios simultáneos | < 10 | 1000+ |
| Escalabilidad | ❌ No | ✅ Sí |
| Backups en caliente | ⚠️ Complicado | ✅ Nativo |
| Replicación | ❌ No | ✅ Sí |
| Transacciones | ⚠️ Básicas | ✅ Completas (ACID) |
| Tipos de datos | ⚠️ Limitados | ✅ Avanzados |
| Índices | ⚠️ Básicos | ✅ Avanzados |

### Casos de Uso Ideales

✅ **PostgreSQL es perfecto para:**
- Empresas con 50+ empleados
- Múltiples usuarios concurrentes
- Ambiente de producción serio
- Necesidad de backups profesionales
- Escalabilidad futura
- Cumplimiento normativo/auditorías

## 🚀 Configuración Rápida

### Con Docker (Recomendado)

```bash
# 1. Configurar variables
cp .env.example .env
nano .env  # Cambiar POSTGRES_PASSWORD

# 2. Iniciar todo (PostgreSQL + App)
docker compose up -d

# 3. Ver logs
docker compose logs -f web
```

**¡Listo!** PostgreSQL y la app están corriendo.

### En Servidor Linux

```bash
# Instalación automática con PostgreSQL
sudo chmod +x install_server_postgres.sh
sudo ./install_server_postgres.sh

# Script instala PostgreSQL automáticamente
```

### Desarrollo Local

```bash
# 1. Instalar PostgreSQL
# Ubuntu/Debian:
sudo apt-get install postgresql postgresql-contrib

# Mac:
brew install postgresql

# Windows:
# Descargar desde https://www.postgresql.org/download/

# 2. Crear base de datos
sudo -u postgres createdb user_management

# 3. Configurar .env
cp .env.example .env
nano .env  # Ajustar POSTGRES_HOST=localhost

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Inicializar
python database.py

# 6. Ejecutar
python app.py
```

## ⚙️ Configuración

### Variables de Entorno (.env)

```env
# PostgreSQL
POSTGRES_HOST=db          # 'localhost' para desarrollo, 'db' para Docker
POSTGRES_PORT=5432
POSTGRES_DB=user_management
POSTGRES_USER=postgres
POSTGRES_PASSWORD=tu_contraseña_super_segura
```

### Conexión Manual

```python
# La app usa esta configuración automáticamente
import psycopg2

conn = psycopg2.connect(
    host='localhost',
    port=5432,
    database='user_management',
    user='postgres',
    password='tu_password'
)
```

## 🔧 Administración

### Acceder a PostgreSQL

```bash
# Con Docker
docker compose exec db psql -U postgres -d user_management

# Servidor local
sudo -u postgres psql user_management

# Ver tablas
\dt

# Ver datos de una tabla
SELECT * FROM usuarios_sistema;

# Salir
\q
```

### pgAdmin (Interfaz Gráfica)

Descomentar en `docker-compose.yml`:

```yaml
pgadmin:
  image: dpage/pgadmin4:latest
  ports:
    - "5050:80"
  environment:
    - PGADMIN_DEFAULT_EMAIL=admin@admin.com
    - PGADMIN_DEFAULT_PASSWORD=admin
```

Acceder en: http://localhost:5050

### Consultas Útiles

```sql
-- Ver usuarios del sistema
SELECT id, username, rol, activo FROM usuarios_sistema;

-- Contar solicitudes por estado
SELECT estado, COUNT(*) FROM solicitudes GROUP BY estado;

-- Ver empleados activos
SELECT * FROM empleados WHERE activo = true;

-- Última actividad
SELECT * FROM bitacora ORDER BY fecha_hora DESC LIMIT 10;

-- Tamaño de la base de datos
SELECT pg_size_pretty(pg_database_size('user_management'));

-- Tablas más grandes
SELECT 
    schemaname || '.' || tablename AS tabla,
    pg_size_pretty(pg_total_relation_size(schemaname || '.' || tablename)) AS tamaño
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname || '.' || tablename) DESC;
```

## 💾 Backups y Restauración

### Backup Completo

```bash
# Con Docker
docker compose exec db pg_dump -U postgres user_management > backup.sql

# Servidor local
pg_dump -U postgres user_management > backup_$(date +%Y%m%d).sql

# Con compresión
pg_dump -U postgres -Fc user_management > backup_$(date +%Y%m%d).dump
```

### Backup Automático (Cron)

```bash
# Editar crontab
crontab -e

# Backup diario a las 2 AM
0 2 * * * pg_dump -U postgres user_management > /backups/db_$(date +\%Y\%m\%d).sql

# Backup con rotación (mantener 7 días)
0 2 * * * pg_dump -U postgres user_management > /backups/db_$(date +\%Y\%m\%d).sql && find /backups -name "db_*.sql" -mtime +7 -delete
```

### Restaurar Backup

```bash
# Desde archivo SQL
psql -U postgres user_management < backup.sql

# Desde archivo dump
pg_restore -U postgres -d user_management backup.dump

# Con Docker
docker compose exec -T db psql -U postgres user_management < backup.sql
```

### Backup de Solo Datos (sin estructura)

```bash
pg_dump -U postgres --data-only user_management > datos.sql
```

### Backup de Solo Estructura (sin datos)

```bash
pg_dump -U postgres --schema-only user_management > estructura.sql
```

## 📊 Monitoreo y Performance

### Ver Conexiones Activas

```sql
SELECT count(*) FROM pg_stat_activity;

-- Conexiones por usuario
SELECT usename, count(*) 
FROM pg_stat_activity 
GROUP BY usename;
```

### Matar Conexiones Bloqueadas

```sql
-- Ver conexiones bloqueadas
SELECT pid, usename, state, query_start 
FROM pg_stat_activity 
WHERE state = 'idle in transaction';

-- Terminar conexión específica
SELECT pg_terminate_backend(12345);  -- Reemplazar con PID
```

### Índices y Performance

```sql
-- Ver uso de índices
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan as num_scans
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;

-- Tablas sin índices usados
SELECT 
    schemaname || '.' || tablename as tabla
FROM pg_stat_user_tables
WHERE idx_scan = 0
  AND schemaname = 'public';
```

### VACUUM (Mantenimiento)

```sql
-- VACUUM básico (libera espacio)
VACUUM;

-- VACUUM ANALYZE (actualiza estadísticas)
VACUUM ANALYZE;

-- VACUUM FULL (reorganiza completamente)
VACUUM FULL;

-- VACUUM de tabla específica
VACUUM ANALYZE usuarios_sistema;
```

## 🔐 Seguridad

### Cambiar Contraseña de PostgreSQL

```sql
ALTER USER postgres WITH PASSWORD 'nueva_contraseña_super_segura';
```

### Crear Usuario con Permisos Limitados

```sql
-- Crear usuario solo para consultas
CREATE USER readonly WITH PASSWORD 'password';
GRANT CONNECT ON DATABASE user_management TO readonly;
GRANT USAGE ON SCHEMA public TO readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly;
```

### Configurar pg_hba.conf

```bash
# Ubicación típica
/etc/postgresql/16/main/pg_hba.conf

# Permitir solo conexiones locales
local   all   postgres   peer
host    user_management   user_mgmt   127.0.0.1/32   md5
```

## 🔄 Migración desde SQLite

Si anteriormente usabas SQLite, aquí está la migración:

```bash
# 1. Exportar datos de SQLite
sqlite3 user_management.db .dump > sqlite_dump.sql

# 2. Convertir formato (puede requerir ajustes manuales)
# SQLite usa autoincrement, PostgreSQL usa SERIAL
# SQLite usa DATETIME, PostgreSQL usa TIMESTAMP

# 3. Importar a PostgreSQL
psql -U postgres user_management < sqlite_dump_convertido.sql
```

## 🚨 Solución de Problemas

### Error: "psycopg2 module not found"

```bash
pip install psycopg2-binary
```

### Error: "Could not connect to server"

```bash
# Verificar que PostgreSQL esté corriendo
systemctl status postgresql

# O con Docker
docker compose ps

# Ver logs
docker compose logs db
```

### Error: "password authentication failed"

```bash
# Verificar credenciales en .env
cat .env | grep POSTGRES

# Resetear contraseña
sudo -u postgres psql
ALTER USER postgres WITH PASSWORD 'nueva_password';
```

### Error: "database does not exist"

```bash
# Crear base de datos
createdb -U postgres user_management

# O con psql
sudo -u postgres psql
CREATE DATABASE user_management;
```

### La app no se conecta a PostgreSQL

```bash
# Verificar que PostgreSQL esté escuchando
netstat -an | grep 5432

# Ver configuración postgresql.conf
sudo nano /etc/postgresql/16/main/postgresql.conf

# Buscar y cambiar:
listen_addresses = 'localhost'  # O '*' para todas las interfaces
```

## 📈 Optimización

### Configuración para Producción

```bash
# /etc/postgresql/16/main/postgresql.conf

# Memoria compartida (25% de RAM)
shared_buffers = 1GB

# Memoria de trabajo
work_mem = 4MB

# Conexiones máximas
max_connections = 100

# Checkpoints
checkpoint_completion_target = 0.9
```

### Reindexar Bases de Datos

```bash
# Reindexar todo
REINDEX DATABASE user_management;

# Reindexar tabla específica
REINDEX TABLE solicitudes;
```

## 📚 Recursos Adicionales

- [Documentación Oficial PostgreSQL](https://www.postgresql.org/docs/)
- [PostgreSQL Tutorial](https://www.postgresqltutorial.com/)
- [pgAdmin Documentation](https://www.pgadmin.org/docs/)
- [Backup Best Practices](https://www.postgresql.org/docs/current/backup.html)

---

**Sistema de Gestión de Usuarios Corporativos v2.0**
*Powered by PostgreSQL*
