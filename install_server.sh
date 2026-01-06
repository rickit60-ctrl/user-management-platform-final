#!/bin/bash
# Script de Instalación para Servidor Ubuntu/Debian
# Sistema de Gestión de Usuarios

set -e

echo "=========================================================="
echo "  Sistema de Gestión de Usuarios - Instalación Servidor"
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
    git \
    curl

echo -e "${YELLOW}3. Creando directorios...${NC}"
mkdir -p $APP_DIR
mkdir -p $LOG_DIR
mkdir -p $APP_DIR/data
mkdir -p $APP_DIR/static/uploads

echo -e "${YELLOW}4. Copiando archivos de la aplicación...${NC}"
# Asumiendo que los archivos están en el directorio actual
cp -r ./* $APP_DIR/
cd $APP_DIR

echo -e "${YELLOW}5. Creando entorno virtual...${NC}"
python3 -m venv $VENV_DIR

echo -e "${YELLOW}6. Instalando dependencias de Python...${NC}"
$VENV_DIR/bin/pip install --upgrade pip
$VENV_DIR/bin/pip install -r requirements-prod.txt

echo -e "${YELLOW}7. Inicializando base de datos...${NC}"
$VENV_DIR/bin/python database.py

echo -e "${YELLOW}8. Configurando permisos...${NC}"
chown -R $APP_USER:$APP_USER $APP_DIR
chown -R $APP_USER:$APP_USER $LOG_DIR
chmod -R 755 $APP_DIR
chmod -R 755 $LOG_DIR

echo -e "${YELLOW}9. Creando archivo de configuración .env...${NC}"
if [ ! -f "$APP_DIR/.env" ]; then
    cp $APP_DIR/.env.example $APP_DIR/.env
    # Generar SECRET_KEY aleatoria
    SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
    sed -i "s/cambiar-por-una-clave-super-segura-aleatoria-larga/$SECRET_KEY/" $APP_DIR/.env
    echo -e "${GREEN}✓ Archivo .env creado. IMPORTANTE: Edita $APP_DIR/.env con tu configuración${NC}"
else
    echo -e "${GREEN}✓ Archivo .env ya existe${NC}"
fi

echo -e "${YELLOW}10. Instalando servicio systemd...${NC}"
cp $APP_DIR/user_management.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable user_management
systemctl start user_management

echo -e "${YELLOW}11. Configurando Nginx...${NC}"
# Crear configuración de Nginx
cat > /etc/nginx/sites-available/user_management << 'EOF'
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
EOF

# Habilitar sitio
ln -sf /etc/nginx/sites-available/user_management /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx

echo -e "${YELLOW}12. Configurando firewall (UFW)...${NC}"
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
echo "Estado del servicio:"
systemctl status user_management --no-pager
echo ""
echo "Accede a la aplicación en:"
echo "  http://$(hostname -I | awk '{print $1}')"
echo "  http://localhost"
echo ""
echo "Comandos útiles:"
echo "  systemctl status user_management   # Ver estado"
echo "  systemctl restart user_management  # Reiniciar"
echo "  systemctl logs user_management     # Ver logs"
echo "  tail -f $LOG_DIR/error.log         # Ver logs en tiempo real"
echo ""
echo "IMPORTANTE:"
echo "1. Edita el archivo $APP_DIR/.env con tu configuración"
echo "2. Configura SSL/HTTPS para producción (Let's Encrypt recomendado)"
echo "3. Cambia las contraseñas por defecto de los usuarios"
echo ""
echo "Para SSL con Let's Encrypt:"
echo "  apt-get install certbot python3-certbot-nginx"
echo "  certbot --nginx -d tu-dominio.com"
echo ""
echo "=========================================================="
