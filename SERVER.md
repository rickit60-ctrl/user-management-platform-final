# 🖥️ Sistema de Gestión de Usuarios - Instalación en Servidor

Guía completa para instalar la aplicación directamente en un servidor Linux (Ubuntu/Debian).

## 📋 Requisitos del Servidor

### Hardware Mínimo
- CPU: 1 core
- RAM: 512 MB
- Disco: 5 GB

### Hardware Recomendado
- CPU: 2 cores
- RAM: 2 GB
- Disco: 20 GB

### Software
- Ubuntu 20.04/22.04 LTS o Debian 11/12
- Python 3.8 o superior
- Nginx
- Acceso SSH con privilegios sudo

## 🚀 Instalación Automática (Recomendado)

### Opción 1: Script de Instalación

```bash
# 1. Conectar al servidor
ssh usuario@tu-servidor

# 2. Descargar/copiar archivos del proyecto
# Si tienes el ZIP:
unzip user_management_platform.zip
cd user_management_platform

# O si usas Git:
git clone tu-repositorio
cd user_management_platform

# 3. Ejecutar script de instalación
sudo chmod +x install_server.sh
sudo ./install_server.sh

# 4. Esperar a que finalice (3-5 minutos)
```

El script automáticamente:
- ✅ Instala todas las dependencias
- ✅ Configura Nginx
- ✅ Crea servicio systemd
- ✅ Inicializa base de datos
- ✅ Configura permisos
- ✅ Inicia la aplicación

## 🔧 Instalación Manual

Si prefieres instalar manualmente o el script falla:

### 1. Actualizar Sistema

```bash
sudo apt-get update
sudo apt-get upgrade -y
```

### 2. Instalar Dependencias

```bash
sudo apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    nginx \
    git \
    curl
```

### 3. Crear Estructura de Directorios

```bash
sudo mkdir -p /var/www/user_management_platform
sudo mkdir -p /var/log/user_management
sudo mkdir -p /var/www/user_management_platform/data
sudo mkdir -p /var/www/user_management_platform/static/uploads
```

### 4. Copiar Archivos

```bash
# Si estás en el directorio del proyecto
sudo cp -r ./* /var/www/user_management_platform/
cd /var/www/user_management_platform
```

### 5. Crear Entorno Virtual

```bash
sudo python3 -m venv /var/www/user_management_platform/venv
```

### 6. Instalar Dependencias Python

```bash
sudo /var/www/user_management_platform/venv/bin/pip install --upgrade pip
sudo /var/www/user_management_platform/venv/bin/pip install -r requirements-prod.txt
```

### 7. Configurar Variables de Entorno

```bash
# Copiar archivo de ejemplo
sudo cp .env.example .env

# Generar SECRET_KEY
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')

# Editar .env
sudo nano .env
```

Cambiar:
```env
SECRET_KEY=tu-clave-generada-aqui
FLASK_ENV=production
```

### 8. Inicializar Base de Datos

```bash
sudo /var/www/user_management_platform/venv/bin/python database.py
```

### 9. Configurar Permisos

```bash
sudo chown -R www-data:www-data /var/www/user_management_platform
sudo chown -R www-data:www-data /var/log/user_management
sudo chmod -R 755 /var/www/user_management_platform
sudo chmod -R 755 /var/log/user_management
```

### 10. Crear Servicio Systemd

```bash
# Copiar archivo de servicio
sudo cp user_management.service /etc/systemd/system/

# Recargar systemd
sudo systemctl daemon-reload

# Habilitar servicio
sudo systemctl enable user_management

# Iniciar servicio
sudo systemctl start user_management

# Verificar estado
sudo systemctl status user_management
```

### 11. Configurar Nginx

```bash
# Crear configuración
sudo nano /etc/nginx/sites-available/user_management
```

Contenido:

```nginx
server {
    listen 80;
    server_name tu-dominio.com;  # Cambiar por tu dominio o IP

    client_max_body_size 16M;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_buffering off;
    }

    location /static {
        alias /var/www/user_management_platform/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

Activar configuración:

```bash
# Crear enlace simbólico
sudo ln -s /etc/nginx/sites-available/user_management /etc/nginx/sites-enabled/

# Eliminar sitio por defecto
sudo rm /etc/nginx/sites-enabled/default

# Probar configuración
sudo nginx -t

# Reiniciar Nginx
sudo systemctl restart nginx
```

### 12. Configurar Firewall

```bash
# Instalar UFW si no está instalado
sudo apt-get install ufw

# Permitir SSH
sudo ufw allow OpenSSH

# Permitir HTTP y HTTPS
sudo ufw allow 'Nginx Full'

# Activar firewall
sudo ufw enable

# Verificar estado
sudo ufw status
```

## 🔒 Configurar SSL/HTTPS (Recomendado)

### Con Let's Encrypt (Gratis)

```bash
# 1. Instalar Certbot
sudo apt-get install certbot python3-certbot-nginx

# 2. Obtener certificado
sudo certbot --nginx -d tu-dominio.com

# 3. Renovación automática (ya está configurada)
sudo certbot renew --dry-run
```

### Con Certificado Propio

```bash
# 1. Copiar certificados
sudo mkdir -p /etc/nginx/ssl
sudo cp tu-certificado.crt /etc/nginx/ssl/cert.pem
sudo cp tu-llave-privada.key /etc/nginx/ssl/key.pem

# 2. Editar configuración de Nginx
sudo nano /etc/nginx/sites-available/user_management
```

Agregar:

```nginx
server {
    listen 443 ssl http2;
    server_name tu-dominio.com;

    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # ... resto de la configuración
}

server {
    listen 80;
    server_name tu-dominio.com;
    return 301 https://$server_name$request_uri;
}
```

## 📊 Gestión del Servicio

### Comandos Systemd

```bash
# Ver estado
sudo systemctl status user_management

# Iniciar
sudo systemctl start user_management

# Detener
sudo systemctl stop user_management

# Reiniciar
sudo systemctl restart user_management

# Ver logs
sudo journalctl -u user_management -f

# Ver logs de errores
sudo journalctl -u user_management -p err

# Ver logs de hoy
sudo journalctl -u user_management --since today
```

### Logs de la Aplicación

```bash
# Logs de acceso
sudo tail -f /var/log/user_management/access.log

# Logs de errores
sudo tail -f /var/log/user_management/error.log

# Últimas 100 líneas
sudo tail -n 100 /var/log/user_management/error.log
```

### Logs de Nginx

```bash
# Logs de acceso
sudo tail -f /var/log/nginx/access.log

# Logs de errores
sudo tail -f /var/log/nginx/error.log
```

## 🔄 Actualizaciones

### Actualizar la Aplicación

```bash
# 1. Hacer backup de la base de datos
sudo cp /var/www/user_management_platform/data/user_management.db \
       /var/www/user_management_platform/data/backup_$(date +%Y%m%d).db

# 2. Detener servicio
sudo systemctl stop user_management

# 3. Actualizar archivos
# Si usas Git:
cd /var/www/user_management_platform
sudo git pull

# Si tienes nuevo ZIP:
# Extraer y copiar archivos nuevos (cuidado con no sobreescribir .env y data/)

# 4. Actualizar dependencias
sudo /var/www/user_management_platform/venv/bin/pip install -r requirements-prod.txt

# 5. Reiniciar servicio
sudo systemctl start user_management

# 6. Verificar logs
sudo journalctl -u user_management -f
```

## 💾 Backups

### Backup Manual

```bash
# Crear directorio de backups
mkdir -p ~/backups

# Backup de base de datos
sudo cp /var/www/user_management_platform/data/user_management.db \
       ~/backups/db_backup_$(date +%Y%m%d_%H%M%S).db

# Backup de archivos subidos
sudo tar -czf ~/backups/uploads_$(date +%Y%m%d).tar.gz \
       /var/www/user_management_platform/static/uploads/
```

### Backup Automático (Cron)

```bash
# Editar crontab
sudo crontab -e

# Agregar línea para backup diario a las 2 AM
0 2 * * * cp /var/www/user_management_platform/data/user_management.db /var/backups/user_mgmt_$(date +\%Y\%m\%d).db && find /var/backups -name "user_mgmt_*.db" -mtime +30 -delete
```

### Restaurar Backup

```bash
# 1. Detener servicio
sudo systemctl stop user_management

# 2. Restaurar base de datos
sudo cp ~/backups/db_backup_20260104_120000.db \
       /var/www/user_management_platform/data/user_management.db

# 3. Ajustar permisos
sudo chown www-data:www-data /var/www/user_management_platform/data/user_management.db

# 4. Reiniciar servicio
sudo systemctl start user_management
```

## 🐛 Solución de Problemas

### El servicio no inicia

```bash
# Ver logs completos
sudo journalctl -u user_management -n 50

# Verificar permisos
sudo chown -R www-data:www-data /var/www/user_management_platform

# Verificar puerto 5000
sudo netstat -tulpn | grep 5000

# Probar manualmente
cd /var/www/user_management_platform
sudo -u www-data venv/bin/python app.py
```

### Nginx muestra error 502

```bash
# Verificar que el servicio esté corriendo
sudo systemctl status user_management

# Verificar logs de Nginx
sudo tail -f /var/log/nginx/error.log

# Reiniciar ambos servicios
sudo systemctl restart user_management
sudo systemctl restart nginx
```

### Error de permisos en base de datos

```bash
sudo chown -R www-data:www-data /var/www/user_management_platform/data
sudo chmod 664 /var/www/user_management_platform/data/user_management.db
```

### Puerto 5000 en uso

Editar `/etc/systemd/system/user_management.service` y cambiar el puerto:

```ini
ExecStart=/var/www/user_management_platform/venv/bin/gunicorn \
          --bind 0.0.0.0:8000 \
          # ...
```

Luego actualizar Nginx y reiniciar:

```bash
sudo systemctl daemon-reload
sudo systemctl restart user_management
```

## 📈 Monitoreo

### Recursos del Sistema

```bash
# CPU y memoria
htop

# Espacio en disco
df -h

# Procesos de la aplicación
ps aux | grep gunicorn
```

### Monitoreo con Netdata (Opcional)

```bash
# Instalar Netdata
bash <(curl -Ss https://my-netdata.io/kickstart.sh)

# Acceder en:
http://tu-servidor:19999
```

## 🔒 Seguridad Adicional

### Fail2ban (Protección contra ataques de fuerza bruta)

```bash
# Instalar
sudo apt-get install fail2ban

# Configurar
sudo nano /etc/fail2ban/jail.local
```

Contenido:

```ini
[nginx-http-auth]
enabled = true

[sshd]
enabled = true
maxretry = 3
```

Reiniciar:

```bash
sudo systemctl restart fail2ban
```

### Actualizaciones Automáticas

```bash
# Instalar
sudo apt-get install unattended-upgrades

# Configurar
sudo dpkg-reconfigure --priority=low unattended-upgrades
```

## 🌍 Acceso Remoto Seguro

### Cambiar Puerto SSH (Opcional)

```bash
sudo nano /etc/ssh/sshd_config

# Cambiar línea:
Port 2222

sudo systemctl restart sshd
sudo ufw allow 2222/tcp
```

### Deshabilitar Login Root

```bash
sudo nano /etc/ssh/sshd_config

# Cambiar:
PermitRootLogin no

sudo systemctl restart sshd
```

---

## 📞 Soporte y Documentación

- **Logs de aplicación**: `/var/log/user_management/`
- **Documentación Docker**: `DOCKER.md`
- **README principal**: `README.md`

**Sistema de Gestión de Usuarios Corporativos v1.2**
