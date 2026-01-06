"""
Modelos de datos para solicitudes
"""
from database import get_db_connection
from datetime import datetime

class Solicitud:
    """Modelo para gestión de solicitudes"""
    
    @staticmethod
    def crear(empleado_id, tipo_accion, solicitante_id, comentarios='', prioridad='normal'):
        """Crear nueva solicitud"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO solicitudes (empleado_id, tipo_accion, solicitante_id, 
                                   comentarios_solicitante, prioridad)
            VALUES (%s, %s, %s, %s, %s)
        ''', (empleado_id, tipo_accion, solicitante_id, comentarios, prioridad))
        
        solicitud_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return solicitud_id
    
    @staticmethod
    def obtener_por_id(solicitud_id):
        """Obtener solicitud por ID con información relacionada"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.*, 
                   e.nombre || ' ' || e.apellido as nombre_empleado,
                   e.cedula, e.departamento, e.puesto,
                   u.nombre_completo as solicitante
            FROM solicitudes s
            JOIN empleados e ON s.empleado_id = e.id
            JOIN usuarios_sistema u ON s.solicitante_id = u.id
            WHERE s.id = %s
        ''', (solicitud_id,))
        
        solicitud = cursor.fetchone()
        conn.close()
        return dict(solicitud) if solicitud else None
    
    @staticmethod
    def listar_por_estado(estado=None, rol_usuario=None, usuario_id=None):
        """Listar solicitudes filtradas por estado y rol"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT s.id, s.tipo_accion, s.estado, s.fecha_solicitud, s.prioridad,
                   e.nombre || ' ' || e.apellido as nombre_empleado,
                   e.departamento,
                   u.nombre_completo as solicitante
            FROM solicitudes s
            JOIN empleados e ON s.empleado_id = e.id
            JOIN usuarios_sistema u ON s.solicitante_id = u.id
            WHERE 1=1
        '''
        params = []
        
        if estado:
            query += ' AND s.estado = %s'
            params.append(estado)
        
        if rol_usuario == 'RRHH' and usuario_id:
            query += ' AND s.solicitante_id = %s'
            params.append(usuario_id)
        
        query += ' ORDER BY s.fecha_solicitud DESC'
        
        cursor.execute(query, params)
        solicitudes = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in solicitudes]
    
    @staticmethod
    def actualizar_estado(solicitud_id, nuevo_estado):
        """Actualizar estado de solicitud"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        campos_fecha = {
            'aprobado_supervisor': 'fecha_aprobacion_supervisor',
            'aprobado_gerente': 'fecha_aprobacion_gerente',
            'ejecutado': 'fecha_ejecucion',
            'cerrado': 'fecha_cierre'
        }
        
        query = 'UPDATE solicitudes SET estado = %s'
        params = [nuevo_estado]
        
        if nuevo_estado in campos_fecha:
            query += f', {campos_fecha[nuevo_estado]} = %s'
            params.append(datetime.now())
        
        query += ' WHERE id = %s'
        params.append(solicitud_id)
        
        cursor.execute(query, params)
        conn.commit()
        conn.close()
    
    @staticmethod
    def agregar_comentario(solicitud_id, rol, comentarios):
        """Agregar comentarios según el rol"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        campos_comentario = {
            'Supervisor': 'comentarios_supervisor',
            'Gerente': 'comentarios_gerente',
            'Tecnologia': 'comentarios_tecnologia'
        }
        
        if rol in campos_comentario:
            cursor.execute(f'''
                UPDATE solicitudes 
                SET {campos_comentario[rol]} = %s
                WHERE id = %s
            ''', (comentarios, solicitud_id))
            
            conn.commit()
        
        conn.close()
    
    @staticmethod
    def agregar_firma(solicitud_id, rol, firma):
        """Agregar firma digital según el rol"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if rol == 'Supervisor':
            campo_firma = 'firma_supervisor'
        elif rol == 'Gerente':
            campo_firma = 'firma_gerente'
        else:
            return
        
        cursor.execute(f'''
            UPDATE solicitudes 
            SET {campo_firma} = %s
            WHERE id = %s
        ''', (firma, solicitud_id))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def obtener_estadisticas(rol_usuario=None, usuario_id=None):
        """Obtener estadísticas de solicitudes"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query_base = 'SELECT COUNT(*) as total FROM solicitudes s'
        where_clause = ''
        
        if rol_usuario == 'RRHH' and usuario_id:
            where_clause = ' WHERE s.solicitante_id = %s'
            params = (usuario_id,)
        else:
            params = ()
        
        # Total de solicitudes
        cursor.execute(query_base + where_clause, params)
        total = cursor.fetchone()['total']
        
        # Por estado
        cursor.execute(f'''
            SELECT estado, COUNT(*) as cantidad
            FROM solicitudes s
            {where_clause}
            GROUP BY estado
        ''', params)
        
        por_estado = {row['estado']: row['cantidad'] for row in cursor.fetchall()}
        
        # Por tipo
        cursor.execute(f'''
            SELECT tipo_accion, COUNT(*) as cantidad
            FROM solicitudes s
            {where_clause}
            GROUP BY tipo_accion
        ''', params)
        
        por_tipo = {row['tipo_accion']: row['cantidad'] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            'total': total,
            'por_estado': por_estado,
            'por_tipo': por_tipo
        }
