# 🚂 Despliegue en Railway.app

Guía completa para desplegar el Sistema de Gestión de Usuarios en Railway.app

---

## 🎯 ¿Por qué Railway?

✅ **Despliegue en 5 minutos** - Automático desde GitHub  
✅ **PostgreSQL incluido** - Base de datos gestionada  
✅ **SSL automático** - HTTPS sin configuración  
✅ **Dominio gratuito** - Subdominio railway.app  
✅ **$5 crédito mensual gratis** - Suficiente para desarrollo  
✅ **Escalable** - Fácil upgrade cuando creces  

---

## 🚀 Despliegue Rápido (5 minutos)

### Opción 1: Desde GitHub (Recomendado)

#### Paso 1: Preparar Repositorio

```bash
# Descomprimir proyecto
unzip user_management_platform.zip
cd user_management_platform

# Inicializar Git
git init
git add .
git commit -m "Initial commit"

# Crear repositorio en GitHub
# Ir a github.com → New Repository → user-management-platform

# Conectar y subir
git remote add origin https://github.com/TU_USUARIO/user-management-platform.git
git branch -M main
git push -u origin main
```

#### Paso 2: Crear Proyecto en Railway

1. **Ir a:** https://railway.app/
2. **Login con GitHub**
3. Click **"New Project"**
4. Click **"Deploy from GitHub repo"**
5. Seleccionar tu repositorio: `user-management-platform`
6. Railway detectará Python automáticamente ✅

#### Paso 3: Agregar PostgreSQL

1. En tu proyecto Railway, click **"New"**
2. Seleccionar **"Database"** → **"Add PostgreSQL"**
3. Railway crea la base de datos automáticamente
4. Variable `DATABASE_URL` se configura automáticamente ✅

#### Paso 4: Configurar Variables de Entorno

En Railway → Tu proyecto → Variables:

```env
# Obligatorias
SECRET_KEY=<generar una clave segura de 32 bytes>
FLASK_ENV=production

# Opcionales (Email)
SMTP_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=notificaciones@tuempresa.com
SMTP_PASSWORD=tu-contraseña-de-aplicacion
SMTP_FROM=notificaciones@tuempresa.com

# Opcional (Personalización)
EMPRESA_NOMBRE=Mi Empresa S.A.
```

**Generar SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

#### Paso 5: Deploy

Railway despliega automáticamente. Espera 2-3 minutos.

#### Paso 6: Inicializar Base de Datos

Railway inicializará automáticamente la base de datos al detectar el entorno Railway:
- Detecta si la BD está vacía
- Crea las 8 tablas
- Inserta usuarios por defecto
- Todo esto sucede cuando se importa app.py

#### Paso 7: Acceder

Railway te da un dominio automático:
```
https://tu-proyecto.up.railway.app
```

**Usuarios por defecto:**
- admin / admin123 (Administrador)
- rrhh01 / rrhh123 (RRHH)
- supervisor01 / super123 (Supervisor)
- gerente01 / gerente123 (Gerente)
- ti01 / ti123 (Tecnología)

---

### Opción 2: Desde Railway CLI

```bash
# Instalar Railway CLI
npm i -g @railway/cli

# Login
railway login

# Crear proyecto
railway init

# Agregar PostgreSQL
railway add

# Desplegar
railway up

# Abrir en navegador
railway open
```

---

## ⚙️ Configuración Detallada

### Variables de Entorno Necesarias

| Variable | Requerida | Valor | Descripción |
|----------|-----------|-------|-------------|
| `DATABASE_URL` | ✅ | Auto | Railway lo configura automáticamente |
| `SECRET_KEY` | ✅ | Manual | Clave secreta de Flask (32 bytes) |
| `FLASK_ENV` | ✅ | `production` | Entorno de Flask |
| `PORT` | ✅ | Auto | Railway lo configura automáticamente |
| `SMTP_ENABLED` | ❌ | `true/false` | Habilitar correos |
| `SMTP_SERVER` | ❌ | `smtp.gmail.com` | Servidor SMTP |
| `SMTP_PORT` | ❌ | `587` | Puerto SMTP |
| `SMTP_USER` | ❌ | Email | Usuario SMTP |
| `SMTP_PASSWORD` | ❌ | Password | Contraseña SMTP |
| `EMPRESA_NOMBRE` | ❌ | Texto | Nombre de empresa |

### Archivos de Configuración

Railway usa estos archivos automáticamente:

**railway.json** - Configuración principal
```json
{
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 120 --preload --access-logfile - --error-logfile - app:app",
    "restartPolicyType": "ON_FAILURE"
  }
}
```

**Procfile** - Comando de inicio alternativo
```
web: gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 120 --preload --access-logfile - --error-logfile - app:app
```

**nixpacks.toml** - Configuración de Nixpacks
```toml
[phases.setup]
nixPkgs = ['python310', 'postgresql']

[phases.install]
cmds = ['pip install -r requirements-prod.txt']

[start]
cmd = 'gunicorn --bind 0.0.0.0:$PORT --workers 2 --preload app:app'
```

**app.py** - Inicialización automática
- Detecta entorno Railway con `RAILWAY_ENVIRONMENT`
- Inicializa BD automáticamente si está vacía
- Crea tablas y usuarios por defecto
- Se ejecuta al importar la app

---

## 🔧 Gestión del Proyecto

### Ver Logs

```bash
# CLI
railway logs

# Web
Railway Dashboard → Tu proyecto → Logs
```

### Reiniciar Aplicación

```bash
# CLI
railway restart

# Web
Railway Dashboard → Settings → Restart
```

### Ver Variables

```bash
railway variables
```

### Ejecutar Comandos

```bash
# Acceder a shell
railway run bash

# Acceder a PostgreSQL
railway run psql $DATABASE_URL
```

### Backup de Base de Datos

```bash
# Obtener DATABASE_URL
railway variables

# Hacer backup
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql
```

---

## 📊 Monitoreo

### Métricas en Railway

Railway Dashboard → Tu proyecto → Metrics:
- CPU usage
- Memory usage
- Network traffic
- Request count

### Ver Estado de Base de Datos

```bash
railway run psql $DATABASE_URL -c "SELECT COUNT(*) FROM usuarios_sistema"
```

---

## 🌐 Dominio Personalizado

### Configurar Dominio Propio

1. Railway Dashboard → Tu proyecto → Settings
2. **Domains** → **Add Domain**
3. Agregar tu dominio: `app.tuempresa.com`
4. Configurar DNS:
   ```
   CNAME app tuproyecto.up.railway.app
   ```
5. Esperar propagación DNS (5-30 min)
6. ✅ SSL automático configurado por Railway

---

## 🔒 Seguridad

### Cambiar Contraseñas

**Importante:** Cambiar contraseñas por defecto:

1. Login como admin
2. Ir a Administración → Usuarios
3. Editar cada usuario
4. Cambiar contraseñas

### Rotar SECRET_KEY

```bash
# Generar nueva
python -c "import secrets; print(secrets.token_hex(32))"

# Actualizar en Railway
railway variables set SECRET_KEY=nueva-clave

# Reiniciar
railway restart
```

---

## 💰 Pricing

### Plan Hobby (Gratis)

- **$5 crédito mensual**
- Hasta 500 horas de ejecución
- 512 MB RAM
- PostgreSQL incluido (compartido)
- Ideal para desarrollo/pruebas

### Plan Pro ($20/mes)

- **$20 crédito mensual**
- Recursos ilimitados
- PostgreSQL dedicado
- Soporte prioritario
- Ideal para producción

**Calculadora:**
https://railway.app/pricing

---

## 🔄 Actualización de Código

### Desde Git (Automático)

```bash
# Hacer cambios localmente
git add .
git commit -m "Update feature X"
git push

# Railway despliega automáticamente ✅
```

### Desde CLI

```bash
railway up
```

---

## 🐛 Troubleshooting

### Error: "Application failed to start"

**Causa:** Error en código o dependencias

**Solución:**
```bash
# Ver logs
railway logs

# Verificar que requirements-prod.txt está correcto
cat requirements-prod.txt
```

### Error: "Database connection failed"

**Causa:** PostgreSQL no está agregado o DATABASE_URL incorrecta

**Solución:**
1. Verificar que PostgreSQL está agregado al proyecto
2. Verificar variables: `railway variables`
3. Ver logs: `railway logs`

### Error: "Port binding failed"

**Causa:** No está usando variable $PORT

**Solución:**
Verificar que el comando en railway.json o Procfile usa correctamente $PORT:
```bash
gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 120 --preload app:app
```

### Base de Datos Vacía

**Causa:** Script de inicialización no corrió

**Solución:**
```bash
# Reiniciar para forzar inicialización
railway restart

# O ejecutar manualmente
railway run python database.py
```

### 502 Bad Gateway

**Causa:** Aplicación no responde

**Solución:**
```bash
# Ver logs
railway logs

# Reiniciar
railway restart
```

---

## 📈 Escalabilidad

### Escalar Verticalmente

Railway Dashboard → Settings → Resources:
- Aumentar RAM
- Aumentar CPU
- Aumentar workers de Gunicorn

### Escalar Horizontalmente

```bash
# Editar railway.json o Procfile
# Cambiar --workers 2 por --workers 4
gunicorn --workers 4 --bind 0.0.0.0:$PORT app:app

# Commit y push
git add railway.json
git commit -m "Scale to 4 workers"
git push
```

---

## 🎓 Recursos

### Documentación Railway

- Guía oficial: https://docs.railway.app/
- Python guide: https://docs.railway.app/guides/python
- PostgreSQL: https://docs.railway.app/databases/postgresql

### Comunidad

- Discord: https://discord.gg/railway
- GitHub: https://github.com/railwayapp

---

## ✅ Checklist de Producción

Antes de usar en producción:

- [ ] Cambiar SECRET_KEY
- [ ] Cambiar contraseñas de usuarios
- [ ] Configurar dominio personalizado
- [ ] Configurar SMTP (emails)
- [ ] Upgrade a plan Pro ($20/mes)
- [ ] Configurar backups automáticos
- [ ] Monitoreo configurado
- [ ] Probar todas las funcionalidades
- [ ] Documentar credenciales en lugar seguro

---

## 🚀 Próximos Pasos

1. **Desplegar** siguiendo esta guía
2. **Cambiar contraseñas** de usuarios
3. **Configurar email** (opcional)
4. **Agregar dominio** personalizado (opcional)
5. **Capacitar usuarios** en el sistema
6. **Monitorear** recursos y logs

---

## 📞 Soporte

**Problemas con Railway:**
- Documentación: https://docs.railway.app/
- Discord: https://discord.gg/railway
- Twitter: @Railway

**Problemas con la Aplicación:**
- Ver logs: `railway logs`
- Revisar documentación en README.md
- Contactar: soporte@empresa.com

---

<div align="center">

**Sistema de Gestión de Usuarios v2.1**

🚂 Desplegado en Railway | 🐘 PostgreSQL | 📧 Email

*Deploy en 5 minutos. Escala en segundos.*

</div>

---

**Última actualización:** Enero 2026
