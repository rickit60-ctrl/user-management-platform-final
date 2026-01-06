# 🐳 Sistema de Gestión de Usuarios - Despliegue con Docker

Esta guía explica cómo desplegar la aplicación usando Docker y Docker Compose.

## 📋 Requisitos Previos

- Docker 20.10 o superior
- Docker Compose 2.0 o superior

### Instalar Docker en Ubuntu/Debian

```bash
# Actualizar sistema
sudo apt-get update

# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Agregar usuario al grupo docker
sudo usermod -aG docker $USER

# Instalar Docker Compose
sudo apt-get install docker-compose-plugin

# Verificar instalación
docker --version
docker compose version
```

## 🚀 Inicio Rápido

### 1. Configurar Variables de Entorno

```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar configuración
nano .env
```

**Cambiar obligatoriamente:**
- `SECRET_KEY` - Generar una clave segura aleatoria

### 2. Construir y Ejecutar

```bash
# Construir imagen
docker compose build

# Iniciar contenedor
docker compose up -d

# Ver logs
docker compose logs -f
```

### 3. Acceder a la Aplicación

Abrir navegador en: **http://localhost:5000**

Usuarios por defecto:
- admin / admin123
- rrhh01 / rrhh123
- supervisor01 / super123
- gerente01 / gerente123
- ti01 / ti123

## 📝 Comandos Útiles

```bash
# Ver estado de contenedores
docker compose ps

# Ver logs en tiempo real
docker compose logs -f web

# Reiniciar aplicación
docker compose restart

# Detener aplicación
docker compose down

# Detener y eliminar volúmenes (⚠️ elimina la BD)
docker compose down -v

# Entrar al contenedor
docker compose exec web bash

# Ver logs del último día
docker compose logs --since 24h web
```

## 🔒 Persistencia de Datos

Los datos se almacenan en volúmenes:

```yaml
volumes:
  - ./data:/app/data              # Base de datos SQLite
  - ./static/uploads:/app/static/uploads  # Archivos subidos
```

### Backup de Datos

```bash
# Hacer backup de la base de datos
docker compose exec web cp /app/data/user_management.db /app/data/backup_$(date +%Y%m%d).db

# Copiar backup al host
docker cp user_management_app:/app/data/backup_*.db ./backups/

# Restaurar backup
docker cp ./backups/backup_20260104.db user_management_app:/app/data/user_management.db
docker compose restart
```

## 🌐 Despliegue con Nginx (Producción)

### Opción 1: Nginx en el mismo host

Editar `docker-compose.yml` y descomentar la sección de nginx:

```yaml
nginx:
  image: nginx:alpine
  container_name: user_management_nginx
  restart: unless-stopped
  ports:
    - "80:80"
    - "443:443"
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf:ro
    - ./ssl:/etc/nginx/ssl:ro
  depends_on:
    - web
  networks:
    - app-network
```

Luego:

```bash
docker compose up -d
```

### Opción 2: Nginx en el host (sin Docker)

Instalar Nginx:

```bash
sudo apt-get install nginx
```

Crear configuración:

```bash
sudo nano /etc/nginx/sites-available/user_management
```

Contenido:

```nginx
server {
    listen 80;
    server_name tu-dominio.com;

    client_max_body_size 16M;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        proxy_pass http://127.0.0.1:5000/static;
    }
}
```

Activar:

```bash
sudo ln -s /etc/nginx/sites-available/user_management /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## 🔐 SSL/HTTPS con Let's Encrypt

### Usando Certbot

```bash
# Instalar Certbot
sudo apt-get install certbot python3-certbot-nginx

# Obtener certificado
sudo certbot --nginx -d tu-dominio.com

# Renovación automática (ya configurada)
sudo certbot renew --dry-run
```

### Usando Docker con Certbot

```bash
# Obtener certificados
docker run -it --rm \
  -v ./ssl:/etc/letsencrypt \
  -p 80:80 \
  certbot/certbot certonly --standalone \
  -d tu-dominio.com

# Configurar en nginx.conf
# Descomentar sección HTTPS y actualizar rutas de certificados
```

## 📊 Monitoreo y Logs

### Ver logs de la aplicación

```bash
# Logs en tiempo real
docker compose logs -f web

# Últimas 100 líneas
docker compose logs --tail=100 web

# Logs de errores
docker compose logs web | grep ERROR
```

### Estadísticas de contenedores

```bash
# Uso de recursos
docker stats user_management_app

# Espacio en disco
docker system df
```

## 🔄 Actualización de la Aplicación

```bash
# 1. Hacer backup
docker compose exec web cp /app/data/user_management.db /app/data/backup.db

# 2. Descargar nueva versión
git pull  # o descomprimir nuevo ZIP

# 3. Reconstruir imagen
docker compose build

# 4. Reiniciar con nueva imagen
docker compose up -d

# 5. Verificar logs
docker compose logs -f web
```

## 🐛 Solución de Problemas

### El contenedor no inicia

```bash
# Ver logs completos
docker compose logs web

# Verificar configuración
docker compose config

# Reconstruir desde cero
docker compose down -v
docker compose build --no-cache
docker compose up -d
```

### Base de datos no se crea

```bash
# Entrar al contenedor
docker compose exec web bash

# Inicializar manualmente
python database.py

# Salir
exit
```

### Problemas de permisos

```bash
# Ajustar permisos en host
sudo chown -R $USER:$USER ./data
sudo chown -R $USER:$USER ./static/uploads
sudo chmod -R 755 ./data
sudo chmod -R 755 ./static/uploads
```

### Puerto 5000 en uso

Editar `docker-compose.yml` y cambiar el puerto:

```yaml
ports:
  - "8080:5000"  # Cambiar 5000 por otro puerto
```

## 🔒 Seguridad

### Checklist de Seguridad

- [ ] Cambiar `SECRET_KEY` en `.env`
- [ ] Cambiar contraseñas por defecto de usuarios
- [ ] Configurar HTTPS/SSL
- [ ] Configurar firewall (UFW)
- [ ] Limitar acceso por IP (si es necesario)
- [ ] Configurar backups automáticos
- [ ] Revisar logs regularmente

### Configurar Firewall UFW

```bash
# Instalar UFW
sudo apt-get install ufw

# Configurar reglas
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS

# Activar
sudo ufw enable
sudo ufw status
```

## 📦 Variables de Entorno Disponibles

| Variable | Descripción | Por Defecto |
|----------|-------------|-------------|
| `FLASK_ENV` | Entorno de Flask | `production` |
| `SECRET_KEY` | Clave secreta de Flask | ⚠️ Cambiar |
| `DATABASE_PATH` | Ruta de la base de datos | `/app/data/user_management.db` |
| `MAX_CONTENT_LENGTH` | Tamaño máximo de archivo | `16777216` (16MB) |
| `SMTP_SERVER` | Servidor SMTP | - |
| `SMTP_PORT` | Puerto SMTP | `587` |
| `SMTP_USER` | Usuario SMTP | - |
| `SMTP_PASSWORD` | Contraseña SMTP | - |

## 🌍 Despliegue en Cloud

### AWS EC2

1. Lanzar instancia Ubuntu 22.04
2. Instalar Docker
3. Clonar repositorio
4. Configurar Security Groups (puertos 80, 443, 22)
5. Ejecutar `docker compose up -d`

### Google Cloud Platform

```bash
# Instalar en VM
gcloud compute ssh tu-instancia

# Instalar Docker
curl -fsSL https://get.docker.com | sh

# Clonar y ejecutar
git clone tu-repo
cd user_management_platform
docker compose up -d
```

### DigitalOcean

1. Crear Droplet Ubuntu
2. Usar script de instalación o Docker
3. Configurar dominio en Networking
4. Instalar SSL con Certbot

## 📞 Soporte

Para problemas o preguntas:
- Revisar logs: `docker compose logs -f`
- Verificar configuración: `docker compose config`
- Consultar README.md principal

---

**Sistema de Gestión de Usuarios Corporativos v1.2**
