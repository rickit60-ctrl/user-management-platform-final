"""
Utilidades: PDF, Bitácora, Notificaciones
"""
from database import get_db_connection
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT

class Bitacora:
    """Gestión de bitácora de auditoría"""
    
    @staticmethod
    def registrar(usuario_id, accion, descripcion='', solicitud_id=None, ip_address=None):
        """Registrar acción en bitácora"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO bitacora (solicitud_id, usuario_id, accion, descripcion, ip_address)
            VALUES (%s, %s, %s, %s, %s)
        ''', (solicitud_id, usuario_id, accion, descripcion, ip_address))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def obtener_por_solicitud(solicitud_id):
        """Obtener bitácora de una solicitud"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.*, u.nombre_completo, u.rol
            FROM bitacora b
            JOIN usuarios_sistema u ON b.usuario_id = u.id
            WHERE b.solicitud_id = %s
            ORDER BY b.fecha_hora DESC
        ''', (solicitud_id,))
        
        registros = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in registros]
    
    @staticmethod
    def obtener_recientes(limite=50):
        """Obtener registros recientes de bitácora"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.*, u.nombre_completo, u.rol
            FROM bitacora b
            JOIN usuarios_sistema u ON b.usuario_id = u.id
            ORDER BY b.fecha_hora DESC
            LIMIT %s
        ''', (limite,))
        
        registros = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in registros]


class GeneradorPDF:
    """Generador de PDFs de solicitudes"""
    
    @staticmethod
    def generar_solicitud(solicitud_data, accesos_data):
        """Generar PDF de solicitud"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elementos = []
        styles = getSampleStyleSheet()
        
        # Estilo personalizado
        titulo_style = ParagraphStyle(
            'TituloPersonalizado',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1a1a2e'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        subtitulo_style = ParagraphStyle(
            'SubtituloPersonalizado',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#16213e'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Título
        elementos.append(Paragraph("SOLICITUD DE ACCESOS DE USUARIO", titulo_style))
        elementos.append(Spacer(1, 0.2*inch))
        
        # Información de la solicitud
        info_data = [
            ['Solicitud #:', str(solicitud_data['id'])],
            ['Fecha:', solicitud_data['fecha_solicitud']],
            ['Tipo de Acción:', solicitud_data['tipo_accion'].upper()],
            ['Estado:', solicitud_data['estado'].upper()],
            ['Prioridad:', solicitud_data['prioridad'].upper()]
        ]
        
        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8e8e8')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a2e')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#cccccc')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elementos.append(info_table)
        elementos.append(Spacer(1, 0.3*inch))
        
        # Información del empleado
        elementos.append(Paragraph("DATOS DEL EMPLEADO", subtitulo_style))
        
        empleado_data = [
            ['Nombre:', solicitud_data['nombre_empleado']],
            ['Cédula:', solicitud_data['cedula']],
            ['Departamento:', solicitud_data['departamento']],
            ['Puesto:', solicitud_data['puesto']]
        ]
        
        empleado_table = Table(empleado_data, colWidths=[2*inch, 4*inch])
        empleado_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8e8e8')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a2e')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#cccccc')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elementos.append(empleado_table)
        elementos.append(Spacer(1, 0.3*inch))
        
        # Accesos solicitados
        elementos.append(Paragraph("ACCESOS SOLICITADOS", subtitulo_style))
        
        accesos_tabla_data = [['Acceso', 'Detalle', 'Aprobado', 'Ejecutado']]
        for acceso in accesos_data:
            accesos_tabla_data.append([
                acceso['tipo_acceso'],
                acceso['detalle'] or '-',
                '✓' if acceso['aprobado'] else '✗',
                '✓' if acceso['ejecutado'] else '✗'
            ])
        
        accesos_table = Table(accesos_tabla_data, colWidths=[2*inch, 2.5*inch, 1*inch, 1*inch])
        accesos_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#cccccc'))
        ]))
        elementos.append(accesos_table)
        elementos.append(Spacer(1, 0.3*inch))
        
        # Comentarios
        if solicitud_data.get('comentarios_solicitante'):
            elementos.append(Paragraph("COMENTARIOS DEL SOLICITANTE", subtitulo_style))
            elementos.append(Paragraph(solicitud_data['comentarios_solicitante'], styles['Normal']))
            elementos.append(Spacer(1, 0.2*inch))
        
        if solicitud_data.get('comentarios_gerente'):
            elementos.append(Paragraph("COMENTARIOS DEL GERENTE", subtitulo_style))
            elementos.append(Paragraph(solicitud_data['comentarios_gerente'], styles['Normal']))
            elementos.append(Spacer(1, 0.2*inch))
        
        # Firmas
        elementos.append(Spacer(1, 0.5*inch))
        firmas_data = [
            ['_____________________', '_____________________'],
            ['Supervisor', 'Gerente'],
            [solicitud_data.get('firma_supervisor', ''), solicitud_data.get('firma_gerente', '')]
        ]
        
        firmas_table = Table(firmas_data, colWidths=[3*inch, 3*inch])
        firmas_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
        ]))
        elementos.append(firmas_table)
        
        # Construir PDF
        doc.build(elementos)
        buffer.seek(0)
        return buffer


class Notificaciones:
    """Sistema de notificaciones (simulado)"""
    
    @staticmethod
    def enviar_notificacion(destinatario, asunto, mensaje, tipo='email'):
        """Enviar notificación (simulado o SMTP real si está configurado)"""
        # En producción, aquí se configuraría SMTP real
        # Por ahora, solo registramos en bitácora
        print(f"[NOTIFICACIÓN] Para: {destinatario}")
        print(f"[ASUNTO] {asunto}")
        print(f"[MENSAJE] {mensaje}")
        return True
    
    @staticmethod
    def notificar_nueva_solicitud(solicitud_data):
        """Notificar nueva solicitud al supervisor"""
        mensaje = f"""
        Nueva solicitud de accesos #{solicitud_data['id']}
        
        Empleado: {solicitud_data['nombre_empleado']}
        Tipo: {solicitud_data['tipo_accion']}
        Solicitante: {solicitud_data['solicitante']}
        
        Por favor revise la solicitud en el sistema.
        """
        
        Notificaciones.enviar_notificacion(
            'supervisor@empresa.com',
            f"Nueva Solicitud #{solicitud_data['id']}",
            mensaje
        )
    
    @staticmethod
    def notificar_aprobacion_supervisor(solicitud_data):
        """Notificar aprobación al gerente"""
        mensaje = f"""
        Solicitud #{solicitud_data['id']} aprobada por Supervisor
        
        Empleado: {solicitud_data['nombre_empleado']}
        Requiere su aprobación final.
        """
        
        Notificaciones.enviar_notificacion(
            'gerente@empresa.com',
            f"Solicitud #{solicitud_data['id']} - Requiere Aprobación",
            mensaje
        )
    
    @staticmethod
    def notificar_aprobacion_gerente(solicitud_data):
        """Notificar aprobación al equipo de TI"""
        mensaje = f"""
        Solicitud #{solicitud_data['id']} APROBADA
        
        Empleado: {solicitud_data['nombre_empleado']}
        Proceda con la ejecución de los accesos aprobados.
        """
        
        Notificaciones.enviar_notificacion(
            'ti@empresa.com',
            f"Solicitud #{solicitud_data['id']} - Lista para Ejecución",
            mensaje
        )
    
    @staticmethod
    def notificar_rechazo(solicitud_data, motivo=''):
        """Notificar rechazo al solicitante"""
        mensaje = f"""
        Solicitud #{solicitud_data['id']} RECHAZADA
        
        Empleado: {solicitud_data['nombre_empleado']}
        Motivo: {motivo}
        """
        
        Notificaciones.enviar_notificacion(
            solicitud_data.get('email_solicitante', 'solicitante@empresa.com'),
            f"Solicitud #{solicitud_data['id']} - Rechazada",
            mensaje
        )
    
    @staticmethod
    def notificar_completado(solicitud_data):
        """Notificar finalización de solicitud"""
        mensaje = f"""
        Solicitud #{solicitud_data['id']} COMPLETADA
        
        Empleado: {solicitud_data['nombre_empleado']}
        Todos los accesos han sido configurados.
        """
        
        Notificaciones.enviar_notificacion(
            solicitud_data.get('email_solicitante', 'solicitante@empresa.com'),
            f"Solicitud #{solicitud_data['id']} - Completada",
            mensaje
        )
