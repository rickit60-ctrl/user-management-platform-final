# 📧 Configuración de Correo Electrónico (SMTP)

Este documento explica cómo configurar el envío de correos electrónicos en el Sistema de Gestión de Usuarios.

## 🎯 Funcionalidades de Email

Una vez configurado, el sistema puede:

✅ **Enviar PDFs de solicitudes** a usuarios específicos  
✅ **Notificaciones de creación de usuario** al empleado con sus credenciales  
✅ **Envío a múltiples destinatarios** (empleado, supervisor, gerente, TI)  
✅ **Correos HTML profesionales** con formato corporativo  
✅ **Adjuntar documentos PDF** automáticamente  

---

## ⚙️ Configuración Rápida

### 1. Editar Archivo .env

```bash
# Copiar plantilla si no existe
cp .env.example .env

# Editar configuración
nano .env
```

### 2. Habilitar y Configurar SMTP

```env
# Habilitar envío de correos
SMTP_ENABLED=true

# Configuración del servidor
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu-email@gmail.com
SMTP_PASSWORD=tu-contraseña-de-aplicacion
SMTP_FROM=notificaciones@tuempresa.com
```

### 3. Reiniciar Aplicación

```bash
# Con Docker
docker compose restart web

# En servidor
sudo systemctl restart user_management
```

---

## 📮 Configuración por Proveedor

### Gmail

**Pasos:**

1. **Habilitar autenticación de 2 factores** en tu cuenta Google
2. **Crear contraseña de aplicación:**
   - Ir a: https://myaccount.google.com/apppasswords
   - Seleccionar "Correo" y "Otro dispositivo"
   - Copiar la contraseña generada (16 caracteres)

**Configuración .env:**

```env
SMTP_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu-email@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop  # Contraseña de aplicación
SMTP_FROM=tu-email@gmail.com
```

**Importante Gmail:**
- ❌ NO uses tu contraseña normal de Gmail
- ✅ USA contraseña de aplicación (16 caracteres)
- ⚠️ Requiere autenticación de 2 factores activada

---

### Outlook / Hotmail

**Configuración .env:**

```env
SMTP_ENABLED=true
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USER=tu-email@outlook.com
SMTP_PASSWORD=tu-contraseña
SMTP_FROM=tu-email@outlook.com
```

**Notas Outlook:**
- Puede requerir "Permitir aplicaciones menos seguras"
- Configurar en: https://account.live.com/activity

---

### Office 365 / Microsoft 365

**Configuración .env:**

```env
SMTP_ENABLED=true
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SMTP_USER=tu-email@tuempresa.com
SMTP_PASSWORD=tu-contraseña
SMTP_FROM=tu-email@tuempresa.com
```

---

### Servidor SMTP Propio

**Configuración .env:**

```env
SMTP_ENABLED=true
SMTP_SERVER=mail.tudominio.com
SMTP_PORT=587               # O 465 para SSL
SMTP_USER=usuario@tudominio.com
SMTP_PASSWORD=tu-contraseña
SMTP_FROM=notificaciones@tudominio.com
```

---

### SendGrid (Servicio de Email)

**Configuración .env:**

```env
SMTP_ENABLED=true
SMTP_SERVER=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=SG.xxxxxxxxxxxxxxxxxxxxxxxxxxxxx  # Tu API Key
SMTP_FROM=verified-email@tudominio.com
```

**Ventajas SendGrid:**
- ✅ 100 correos/día gratis
- ✅ Alta entregabilidad
- ✅ Estadísticas detalladas
- Registro: https://signup.sendgrid.com/

---

## 🧪 Probar Configuración

### Desde la Interfaz Web

1. Ir a **Administración** → **Usuarios del Sistema**
2. Scroll hasta **Configuración de Correo Electrónico (SMTP)**
3. Ingresar un email de prueba
4. Click en **Enviar Correo de Prueba**
5. Verificar que llegue el correo

### Desde Línea de Comandos (Desarrollo)

```python
python
>>> from email_service import EmailService
>>> EmailService.send_test_email('tu@email.com')
>>> exit()
```

---

## 📤 Cómo Usar el Envío de Correos

### Enviar PDF de Solicitud

1. Abrir una solicitud **Cerrada** o **Ejecutada**
2. Click en botón **📧 Enviar por Correo**
3. Seleccionar destinatarios:
   - ✅ Empleado (si tiene email registrado)
   - ✅ Solicitante (RRHH)
   - ✅ Supervisor
   - ✅ Gerente
   - ✅ Tecnología
4. Opcionalmente agregar email adicional
5. Seleccionar tipo de notificación
6. Click **Enviar Correo**

El PDF se adjunta automáticamente al correo.

### Contenido del Correo

Los correos incluyen:
- **Encabezado profesional** con logo de empresa
- **Información de la solicitud** (ID, empleado, fecha)
- **PDF adjunto** con todos los detalles
- **Formato HTML** responsive
- **Footer** corporativo

---

## 🔒 Seguridad

### Mejores Prácticas

✅ **Usar contraseñas de aplicación**, no contraseñas principales  
✅ **Guardar credenciales en .env**, nunca en el código  
✅ **No compartir archivo .env**, agregarlo a .gitignore  
✅ **Rotar contraseñas** periódicamente  
✅ **Usar emails dedicados** para notificaciones  

### Proteger Credenciales

```bash
# Permisos seguros del archivo .env
chmod 600 .env
chown www-data:www-data .env  # En servidor

# Nunca incluir en control de versiones
echo ".env" >> .gitignore
```

---

## 🚨 Solución de Problemas

### "SMTP not configured"

**Causa:** SMTP_ENABLED=false o credenciales faltantes

**Solución:**
```env
SMTP_ENABLED=true
SMTP_USER=tu-email@gmail.com
SMTP_PASSWORD=tu-contraseña
```

---

### "Authentication failed"

**Gmail:**
- Verificar que tengas autenticación de 2 factores
- Usar contraseña de aplicación, no contraseña normal
- Generar nueva contraseña: https://myaccount.google.com/apppasswords

**Outlook:**
- Verificar usuario y contraseña
- Habilitar "Permitir aplicaciones menos seguras"

---

### "Connection refused / timeout"

**Causa:** Firewall bloqueando puerto 587

**Solución:**
```bash
# Verificar conectividad
telnet smtp.gmail.com 587

# Permitir puerto en firewall
sudo ufw allow 587/tcp
```

---

### "Sender address rejected"

**Causa:** SMTP_FROM no coincide con SMTP_USER

**Solución:**
```env
# Asegurarse de que coincidan
SMTP_USER=notificaciones@empresa.com
SMTP_FROM=notificaciones@empresa.com
```

---

### Emails van a Spam

**Soluciones:**

1. **SPF Record:** Agregar registro SPF en DNS
```
v=spf1 include:_spf.google.com ~all
```

2. **DKIM:** Configurar firma DKIM (requiere acceso DNS)

3. **Usar servicio dedicado:** SendGrid, Mailgun, Amazon SES

4. **Email verificado:** Usar email corporativo verificado

---

## 📊 Logs de Email

### Ver Logs de Correo

```bash
# Docker
docker compose logs -f web | grep "Email"

# Servidor
tail -f /var/log/user_management/error.log | grep "Email"
```

### Registros en Bitácora

Todos los envíos de email se registran en la bitácora del sistema:
- Fecha y hora
- Usuario que envió
- Destinatarios
- Solicitud relacionada

---

## 🔧 Configuración Avanzada

### Cambiar Puerto

```env
# SSL (puerto 465)
SMTP_PORT=465

# TLS (puerto 587)
SMTP_PORT=587
```

### Múltiples Remitentes

```env
# Email de envío diferente al de autenticación
SMTP_USER=smtp-user@empresa.com
SMTP_FROM=notificaciones@empresa.com
```

### Nombre de Empresa

```env
# Aparece en el encabezado de los correos
EMPRESA_NOMBRE=Mi Empresa S.A.
```

---

## 📝 Plantillas de Correo

El sistema incluye plantillas HTML profesionales para:

1. **Envío de PDF** - Para compartir documentos de solicitudes
2. **Bienvenida de empleado** - Al crear nuevo usuario
3. **Correo de prueba** - Para verificar configuración

Todas las plantillas incluyen:
- Diseño responsive (móvil y desktop)
- Colores corporativos
- Formato profesional
- Footer con información de empresa

---

## 🎨 Personalización

### Modificar Plantillas

Editar `email_service.py`:

```python
# Cambiar colores
background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);

# Cambiar textos
subject = f"{EMPRESA_NOMBRE} - Tu mensaje aquí"
```

### Agregar Logo

```python
# En plantilla HTML
<img src="https://tuempresa.com/logo.png" alt="Logo" style="max-width: 200px;">
```

---

## 📞 Soporte

### Problemas Comunes

| Problema | Solución |
|----------|----------|
| No llegan correos | Verificar spam, revisar logs |
| Error 535 | Credenciales incorrectas |
| Error 550 | Email destinatario inválido |
| Timeout | Firewall bloqueando puerto |

### Recursos Adicionales

- [Gmail App Passwords](https://support.google.com/accounts/answer/185833)
- [SendGrid Free Plan](https://sendgrid.com/pricing/)
- [Python smtplib Docs](https://docs.python.org/3/library/smtplib.html)

---

**Sistema de Gestión de Usuarios Corporativos**  
*Versión 2.1 - Con soporte de correo electrónico*
