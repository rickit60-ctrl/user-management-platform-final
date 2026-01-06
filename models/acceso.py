"""
Modelo de datos para accesos
"""
from database import get_db_connection
from datetime import datetime

class Acceso:
    """Modelo para gestión de accesos"""
    
    # Tipos de accesos disponibles
    TIPOS_ACCESO = {
        'red': 'Red de Cómputos',
        'correo': 'Correo Electrónico',
        'internet_full': 'Internet (Full)',
        'internet_limitado': 'Internet (Limitado)',
        'vpn': 'VPN',
        'dbs': 'Sistema DBS',
        'coda': 'Sistema CODA',
        'sisweb': 'SIS Web',
        'sap': 'Sistema SAP',
        'impresoras': 'Acceso a Impresoras',
        'carpetas': 'Carpetas Compartidas',
        'licencias': 'Licencias de Software',
        'otro': 'Otro'
    }
    
    @staticmethod
    def agregar_acceso(solicitud_id, tipo_acceso, detalle='', temporal=False, fecha_vencimiento=None):
        """Agregar acceso a una solicitud"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO accesos_solicitud (solicitud_id, tipo_acceso, detalle, temporal, fecha_vencimiento)
            VALUES (%s, %s, %s, %s, %s)
        ''', (solicitud_id, tipo_acceso, detalle, temporal, fecha_vencimiento))
        
        acceso_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return acceso_id
    
    @staticmethod
    def obtener_por_solicitud(solicitud_id):
        """Obtener todos los accesos de una solicitud"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM accesos_solicitud
            WHERE solicitud_id = %s
            ORDER BY id
        ''', (solicitud_id,))
        
        accesos = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in accesos]
    
    @staticmethod
    def aprobar_acceso(acceso_id):
        """Marcar acceso como aprobado"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE accesos_solicitud
            SET aprobado = 1
            WHERE id = %s
        ''', (acceso_id,))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def rechazar_acceso(acceso_id):
        """Marcar acceso como no aprobado"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE accesos_solicitud
            SET aprobado = 0
            WHERE id = %s
        ''', (acceso_id,))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def marcar_ejecutado(acceso_id, notas_tecnicas=''):
        """Marcar acceso como ejecutado"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE accesos_solicitud
            SET ejecutado = 1, fecha_ejecucion = %s, notas_tecnicas = %s
            WHERE id = %s
        ''', (datetime.now(), notas_tecnicas, acceso_id))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def actualizar_acceso(acceso_id, datos):
        """Actualizar información de un acceso"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        campos = []
        valores = []
        
        campos_permitidos = ['tipo_acceso', 'detalle', 'aprobado', 'ejecutado', 
                           'notas_tecnicas', 'temporal', 'fecha_vencimiento']
        
        for campo in campos_permitidos:
            if campo in datos:
                campos.append(f'{campo} = %s')
                valores.append(datos[campo])
        
        if campos:
            valores.append(acceso_id)
            query = f'UPDATE accesos_solicitud SET {", ".join(campos)} WHERE id = %s'
            cursor.execute(query, valores)
            conn.commit()
        
        conn.close()
    
    @staticmethod
    def eliminar_acceso(acceso_id):
        """Eliminar un acceso"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM accesos_solicitud WHERE id = %s', (acceso_id,))
        conn.commit()
        conn.close()
    
    @staticmethod
    def verificar_todos_ejecutados(solicitud_id):
        """Verificar si todos los accesos aprobados están ejecutados"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) as pendientes
            FROM accesos_solicitud
            WHERE solicitud_id = %s AND aprobado = 1 AND ejecutado = 0
        ''', (solicitud_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result['pendientes'] == 0
    
    @staticmethod
    def obtener_accesos_temporales_vencidos():
        """Obtener accesos temporales que han vencido"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.*, s.empleado_id, e.nombre || ' ' || e.apellido as nombre_empleado
            FROM accesos_solicitud a
            JOIN solicitudes s ON a.solicitud_id = s.id
            JOIN empleados e ON s.empleado_id = e.id
            WHERE a.temporal = 1 
            AND a.fecha_vencimiento < date('now')
            AND a.ejecutado = 1
        ''')
        
        accesos = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in accesos]
