#!/bin/bash
# Script de Instalación para Servidor Ubuntu/Debian con PostgreSQL
# Sistema de Gestión de Usuarios

set -e

echo "=========================================================="
echo "  Sistema de Gestión - Instalación con PostgreSQL"
echo "=========================================================="
echo ""

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Variables
APP_DIR="/var/www/user_management_platform"
APP_USER="www-data"
VENV_DIR="$APP_DIR/venv"
LOG_DIR="/var/log/user_management"

# Variables PostgreSQL
POSTGRES_DB="user_management"
POSTGRES_USER="user_mgmt"
POSTGRES_PASSWORD=$(openssl rand -base64 32)

# Verificar que se ejecuta como root
if [[ $EUID -ne 0 ]]; then
   echo "Este script debe ejecutarse como root (sudo)" 
   exit 1
fi

echo -e "${YELLOW}1. Actualizando sistema...${NC}"
apt-get update
apt-get upgrade -y

echo -e "${YELLOW}2. Instalando dependencias...${NC}"
apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    nginx \
    postgresql \
    postgresql-contrib \
    libpq-dev \
    git \
    curl

echo -e "${YELLOW}3. Configurando PostgreSQL...${NC}"
# Iniciar PostgreSQL
systemctl start postgresql
systemctl enable postgresql

# Crear usuario y base de datos PostgreSQL
sudo -u postgres psql <<SQL
CREATE USER $POSTGRES_USER WITH PASSWORD '$POSTGRES_PASSWORD';
CREATE DATABASE $POSTGRES_DB OWNER $POSTGRES_USER;
GRANT ALL PRIVILEGES ON DATABASE $POSTGRES_DB TO $POSTGRES_USER;
\q
SQL

echo -e "${GREEN}✓ PostgreSQL configurado${NC}"
echo -e "${GREEN}   Base de datos: $POSTGRES_DB${NC}"
echo -e "${GREEN}   Usuario: $POSTGRES_USER${NC}"

echo -e "${YELLOW}4. Creando directorios...${NC}"
mkdir -p $APP_DIR
mkdir -p $LOG_DIR
mkdir -p $APP_DIR/static/uploads

echo -e "${YELLOW}5. Copiando archivos de la aplicación...${NC}"
cp -r ./* $APP_DIR/
cd $APP_DIR

echo -e "${YELLOW}6. Creando entorno virtual...${NC}"
python3 -m venv $VENV_DIR

echo -e "${YELLOW}7. Instalando dependencias de Python...${NC}"
$VENV_DIR/bin/pip install --upgrade pip
$VENV_DIR/bin/pip install -r requirements-prod.txt

echo -e "${YELLOW}8. Configurando variables de entorno...${NC}"
if [ ! -f "$APP_DIR/.env" ]; then
    cat > $APP_DIR/.env << ENVFILE
FLASK_ENV=production
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')

# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=$POSTGRES_DB
POSTGRES_USER=$POSTGRES_USER
POSTGRES_PASSWORD=$POSTGRES_PASSWORD

# Servidor
HOST=0.0.0.0
PORT=5000
WORKERS=4
MAX_CONTENT_LENGTH=16777216
ENVFILE
    echo -e "${GREEN}✓ Archivo .env creado${NC}"
else
    echo -e "${GREEN}✓ Archivo .env ya existe${NC}"
fi

echo -e "${YELLOW}9. Inicializando base de datos...${NC}"
$VENV_DIR/bin/python database.py

echo -e "${YELLOW}10. Configurando permisos...${NC}"
chown -R $APP_USER:$APP_USER $APP_DIR
chown -R $APP_USER:$APP_USER $LOG_DIR
chmod -R 755 $APP_DIR
chmod -R 755 $LOG_DIR

echo -e "${YELLOW}11. Creando servicio systemd...${NC}"
cat > /etc/systemd/system/user_management.service << SERVICEEOF
[Unit]
Description=Sistema de Gestión de Usuarios - Gunicorn
After=network.target postgresql.service
Requires=postgresql.service

[Service]
Type=notify
User=$APP_USER
Group=$APP_USER
WorkingDirectory=$APP_DIR
Environment="PATH=$VENV_DIR/bin"
EnvironmentFile=$APP_DIR/.env
ExecStart=$VENV_DIR/bin/gunicorn \\
          --workers 4 \\
          --bind 0.0.0.0:5000 \\
          --timeout 120 \\
          --access-logfile $LOG_DIR/access.log \\
          --error-logfile $LOG_DIR/error.log \\
          --log-level info \\
          app:app
ExecReload=/bin/kill -s HUP \$MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure
RestartSec=10s

[Install]
WantedBy=multi-user.target
SERVICEEOF

systemctl daemon-reload
systemctl enable user_management
systemctl start user_management

echo -e "${YELLOW}12. Configurando Nginx...${NC}"
cat > /etc/nginx/sites-available/user_management << 'NGINXEOF'
server {
    listen 80;
    server_name _;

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
NGINXEOF

ln -sf /etc/nginx/sites-available/user_management /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx

echo -e "${YELLOW}13. Configurando firewall (UFW)...${NC}"
if command -v ufw &> /dev/null; then
    ufw allow 'Nginx Full'
    ufw allow OpenSSH
    echo -e "${GREEN}✓ Firewall configurado${NC}"
fi

echo ""
echo "=========================================================="
echo -e "${GREEN}  ✓ INSTALACIÓN COMPLETADA EXITOSAMENTE${NC}"
echo "=========================================================="
echo ""
echo "Base de Datos PostgreSQL:"
echo "  Database: $POSTGRES_DB"
echo "  User: $POSTGRES_USER"
echo "  Password: $POSTGRES_PASSWORD"
echo ""
echo "  ⚠️  Guarda esta contraseña en lugar seguro!"
echo ""
echo "Accede a la aplicación en:"
echo "  http://$(hostname -I | awk '{print $1}')"
echo "  http://localhost"
echo ""
echo "Usuarios de la aplicación:"
echo "  admin / admin123"
echo "  rrhh01 / rrhh123"
echo "  supervisor01 / super123"
echo "  gerente01 / gerente123"
echo "  ti01 / ti123"
echo ""
echo "Comandos útiles:"
echo "  systemctl status user_management   # Ver estado"
echo "  systemctl restart user_management  # Reiniciar"
echo "  journalctl -u user_management -f   # Ver logs"
echo "  sudo -u postgres psql $POSTGRES_DB # Acceder a PostgreSQL"
echo ""
echo "Para SSL/HTTPS:"
echo "  apt-get install certbot python3-certbot-nginx"
echo "  certbot --nginx -d tu-dominio.com"
echo ""
echo "=========================================================="
