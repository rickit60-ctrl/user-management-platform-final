"""
Módulo de Envío de Correos Electrónicos
Sistema de Gestión de Usuarios Corporativos
"""
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Configuración SMTP desde variables de entorno
SMTP_ENABLED = os.getenv('SMTP_ENABLED', 'false').lower() == 'true'
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SMTP_USER = os.getenv('SMTP_USER', '')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
SMTP_FROM = os.getenv('SMTP_FROM', SMTP_USER)
EMPRESA_NOMBRE = os.getenv('EMPRESA_NOMBRE', 'Mi Empresa S.A.')

class EmailService:
    """Servicio de envío de correos electrónicos"""
    
    @staticmethod
    def is_configured():
        """Verificar si SMTP está configurado"""
        return SMTP_ENABLED and SMTP_USER and SMTP_PASSWORD
    
    @staticmethod
    def send_email(to_email, subject, body_html, body_text=None, attachments=None):
        """
        Enviar correo electrónico
        
        Args:
            to_email: Email del destinatario o lista de emails
            subject: Asunto del correo
            body_html: Cuerpo del mensaje en HTML
            body_text: Cuerpo del mensaje en texto plano (opcional)
            attachments: Lista de rutas de archivos para adjuntar (opcional)
        
        Returns:
            tuple: (success: bool, message: str)
        """
        if not EmailService.is_configured():
            return False, "SMTP no está configurado. Habilita SMTP_ENABLED y configura credenciales en .env"
        
        try:
            # Convertir destinatario a lista si es string
            if isinstance(to_email, str):
                to_email = [to_email]
            
            # Crear mensaje
            msg = MIMEMultipart('alternative')
            msg['From'] = SMTP_FROM
            msg['To'] = ', '.join(to_email)
            msg['Subject'] = subject
            msg['Date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S %z')
            
            # Cuerpo del mensaje
            if body_text:
                msg.attach(MIMEText(body_text, 'plain', 'utf-8'))
            msg.attach(MIMEText(body_html, 'html', 'utf-8'))
            
            # Adjuntar archivos
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        with open(file_path, 'rb') as f:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(f.read())
                            encoders.encode_base64(part)
                            filename = os.path.basename(file_path)
                            part.add_header('Content-Disposition', f'attachment; filename="{filename}"')
                            msg.attach(part)
            
            # Enviar correo
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.send_message(msg)
            
            return True, f"Correo enviado exitosamente a {', '.join(to_email)}"
        
        except Exception as e:
            return False, f"Error al enviar correo: {str(e)}"
    
    @staticmethod
    def send_solicitud_pdf(solicitud_id, empleado_nombre, destinatarios, pdf_path, tipo_notificacion="creacion"):
        """
        Enviar PDF de solicitud por correo
        
        Args:
            solicitud_id: ID de la solicitud
            empleado_nombre: Nombre del empleado
            destinatarios: Lista de emails o email único
            pdf_path: Ruta del archivo PDF
            tipo_notificacion: Tipo de notificación (creacion, aprobacion, ejecucion)
        """
        
        # Títulos según tipo de notificación
        titulos = {
            "creacion": "Nueva Solicitud de Accesos",
            "aprobacion": "Solicitud Aprobada",
            "ejecucion": "Solicitud Ejecutada",
            "cierre": "Solicitud Completada"
        }
        
        subject = f"{EMPRESA_NOMBRE} - {titulos.get(tipo_notificacion, 'Solicitud')} #{solicitud_id}"
        
        # Cuerpo HTML
        body_html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: white;
            padding: 30px;
            border-radius: 10px 10px 0 0;
            text-align: center;
        }}
        .content {{
            background: #f8f9fa;
            padding: 30px;
            border-radius: 0 0 10px 10px;
        }}
        .info-box {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #06b6d4;
        }}
        .button {{
            display: inline-block;
            padding: 12px 30px;
            background: #06b6d4;
            color: white !important;
            text-decoration: none;
            border-radius: 5px;
            margin: 20px 0;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
            font-size: 12px;
        }}
        .highlight {{
            color: #06b6d4;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📋 {titulos.get(tipo_notificacion, 'Solicitud de Accesos')}</h1>
        <p style="margin: 0; opacity: 0.9;">{EMPRESA_NOMBRE}</p>
    </div>
    
    <div class="content">
        <p>Estimado usuario,</p>
        
        <div class="info-box">
            <p>Se ha procesado una solicitud de accesos con los siguientes datos:</p>
            <ul style="list-style: none; padding-left: 0;">
                <li>📄 <strong>Solicitud:</strong> <span class="highlight">#{solicitud_id}</span></li>
                <li>👤 <strong>Empleado:</strong> {empleado_nombre}</li>
                <li>📅 <strong>Fecha:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M')}</li>
            </ul>
        </div>
        
        <p>Adjunto a este correo encontrarás el documento PDF con todos los detalles de la solicitud.</p>
        
        <p style="background: #fff3cd; padding: 15px; border-radius: 5px; border-left: 4px solid #ffc107;">
            ⚠️ <strong>Importante:</strong> Este es un correo automático del sistema de gestión de usuarios. 
            Por favor, revisa el documento adjunto para más información.
        </p>
    </div>
    
    <div class="footer">
        <p>Sistema de Gestión de Usuarios Corporativos</p>
        <p>{EMPRESA_NOMBRE}</p>
        <p style="font-size: 10px; color: #999;">
            Este es un correo automático, por favor no responder.
        </p>
    </div>
</body>
</html>
        """
        
        # Cuerpo texto plano
        body_text = f"""
{EMPRESA_NOMBRE}
{titulos.get(tipo_notificacion, 'Solicitud de Accesos')}

Estimado usuario,

Se ha procesado una solicitud de accesos:

- Solicitud: #{solicitud_id}
- Empleado: {empleado_nombre}
- Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}

Adjunto encontrarás el documento PDF con los detalles.

---
Sistema de Gestión de Usuarios Corporativos
{EMPRESA_NOMBRE}
Este es un correo automático, por favor no responder.
        """
        
        return EmailService.send_email(
            to_email=destinatarios,
            subject=subject,
            body_html=body_html,
            body_text=body_text,
            attachments=[pdf_path] if pdf_path else None
        )
    
    @staticmethod
    def send_new_user_notification(empleado_data, accesos_list, credenciales=None):
        """
        Enviar notificación de creación de nuevo usuario
        
        Args:
            empleado_data: Diccionario con datos del empleado
            accesos_list: Lista de accesos otorgados
            credenciales: Diccionario con usuario y contraseña (opcional)
        """
        to_email = empleado_data.get('email_personal')
        if not to_email:
            return False, "El empleado no tiene email personal registrado"
        
        subject = f"{EMPRESA_NOMBRE} - Bienvenido al equipo"
        
        # Construir lista de accesos
        accesos_html = "".join([f"<li>✓ {acceso}</li>" for acceso in accesos_list])
        
        # Sección de credenciales si se proporcionan
        credenciales_html = ""
        if credenciales:
            credenciales_html = f"""
            <div class="info-box" style="background: #d4edda; border-left: 4px solid #28a745;">
                <h3 style="margin-top: 0; color: #155724;">🔐 Tus Credenciales de Acceso</h3>
                <p><strong>Usuario:</strong> {credenciales.get('usuario')}</p>
                <p><strong>Contraseña temporal:</strong> {credenciales.get('password')}</p>
                <p style="color: #856404; background: #fff3cd; padding: 10px; border-radius: 5px;">
                    ⚠️ Por favor, cambia tu contraseña en el primer inicio de sesión.
                </p>
            </div>
            """
        
        body_html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%);
            color: white;
            padding: 40px;
            border-radius: 10px 10px 0 0;
            text-align: center;
        }}
        .content {{
            background: #f8f9fa;
            padding: 30px;
            border-radius: 0 0 10px 10px;
        }}
        .info-box {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #06b6d4;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🎉 ¡Bienvenido a {EMPRESA_NOMBRE}!</h1>
        <p style="margin: 0; opacity: 0.9; font-size: 18px;">
            Hola, {empleado_data.get('nombre')} {empleado_data.get('apellido')}
        </p>
    </div>
    
    <div class="content">
        <p>Nos complace darte la bienvenida al equipo de <strong>{EMPRESA_NOMBRE}</strong>.</p>
        
        <div class="info-box">
            <h3 style="margin-top: 0; color: #06b6d4;">📋 Información de tu Perfil</h3>
            <ul style="list-style: none; padding-left: 0;">
                <li><strong>Departamento:</strong> {empleado_data.get('departamento')}</li>
                <li><strong>Puesto:</strong> {empleado_data.get('puesto')}</li>
                <li><strong>Fecha de ingreso:</strong> {empleado_data.get('fecha_ingreso')}</li>
            </ul>
        </div>
        
        {credenciales_html}
        
        <div class="info-box">
            <h3 style="margin-top: 0; color: #06b6d4;">🔓 Accesos Otorgados</h3>
            <ul>
                {accesos_html}
            </ul>
        </div>
        
        <p>Si tienes alguna pregunta o necesitas ayuda, no dudes en contactar al departamento de TI.</p>
        
        <p><strong>¡Éxito en tu nueva posición!</strong></p>
    </div>
    
    <div class="footer">
        <p>Sistema de Gestión de Usuarios Corporativos</p>
        <p>{EMPRESA_NOMBRE}</p>
        <p style="font-size: 10px; color: #999;">
            Este es un correo automático, por favor no responder.
        </p>
    </div>
</body>
</html>
        """
        
        body_text = f"""
¡Bienvenido a {EMPRESA_NOMBRE}!

Hola, {empleado_data.get('nombre')} {empleado_data.get('apellido')}

Información de tu perfil:
- Departamento: {empleado_data.get('departamento')}
- Puesto: {empleado_data.get('puesto')}
- Fecha de ingreso: {empleado_data.get('fecha_ingreso')}

Accesos otorgados:
{chr(10).join([f'- {acceso}' for acceso in accesos_list])}

Si tienes alguna pregunta, contacta al departamento de TI.

¡Éxito en tu nueva posición!

---
Sistema de Gestión de Usuarios Corporativos
{EMPRESA_NOMBRE}
        """
        
        return EmailService.send_email(
            to_email=to_email,
            subject=subject,
            body_html=body_html,
            body_text=body_text
        )
    
    @staticmethod
    def send_test_email(to_email):
        """Enviar correo de prueba"""
        subject = f"{EMPRESA_NOMBRE} - Correo de Prueba"
        
        body_html = """
<!DOCTYPE html>
<html>
<head>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }
        .success-box {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            padding: 20px;
            border-radius: 5px;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="success-box">
        <h2>✅ ¡Configuración SMTP Exitosa!</h2>
        <p>El sistema de correos está funcionando correctamente.</p>
        <p>Este es un correo de prueba del Sistema de Gestión de Usuarios.</p>
    </div>
</body>
</html>
        """
        
        body_text = """
✅ ¡Configuración SMTP Exitosa!

El sistema de correos está funcionando correctamente.
Este es un correo de prueba del Sistema de Gestión de Usuarios.
        """
        
        return EmailService.send_email(
            to_email=to_email,
            subject=subject,
            body_html=body_html,
            body_text=body_text
        )
