#!/bin/bash
set -e

echo "==================================================="
echo "  Sistema de Gestión de Usuarios - Inicializando"
echo "==================================================="

# Esperar a que PostgreSQL esté listo
echo "⏳ Esperando a que PostgreSQL esté listo..."
until PGPASSWORD=$POSTGRES_PASSWORD psql -h "$POSTGRES_HOST" -U "$POSTGRES_USER" -d postgres -c '\q' 2>/dev/null; do
  echo "   PostgreSQL no está listo - esperando..."
  sleep 2
done
echo "✅ PostgreSQL está listo!"

# Verificar si las tablas existen
echo "📊 Verificando base de datos..."
TABLE_COUNT=$(PGPASSWORD=$POSTGRES_PASSWORD psql -h "$POSTGRES_HOST" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tAc "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE';" 2>/dev/null || echo "0")

if [ "$TABLE_COUNT" -eq "0" ]; then
    echo "📦 Base de datos vacía. Inicializando estructura y datos..."
    python database.py
    echo "✅ Base de datos inicializada con éxito"
else
    echo "✅ Base de datos ya inicializada (${TABLE_COUNT} tablas encontradas)"
fi

# Crear directorio de uploads si no existe
mkdir -p /app/static/uploads

echo "🚀 Iniciando aplicación..."
echo "==================================================="

# Ejecutar comando
exec "$@"
