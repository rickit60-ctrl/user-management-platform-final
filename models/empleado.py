"""
Modelo de datos para empleados
"""
from database import get_db_connection

class Empleado:
    """Modelo para gestión de empleados"""
    
    @staticmethod
    def crear(cedula, nombre, apellido, email_personal, telefono, 
              departamento, puesto, fecha_ingreso, supervisor_id=None):
        """Crear nuevo empleado"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO empleados (cedula, nombre, apellido, email_personal, 
                                 telefono, departamento, puesto, fecha_ingreso, supervisor_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ''', (cedula, nombre, apellido, email_personal, telefono, 
              departamento, puesto, fecha_ingreso, supervisor_id))
        
        empleado_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return empleado_id
    
    @staticmethod
    def obtener_por_id(empleado_id):
        """Obtener empleado por ID"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT e.*, 
                   u.nombre_completo as supervisor_nombre
            FROM empleados e
            LEFT JOIN usuarios_sistema u ON e.supervisor_id = u.id
            WHERE e.id = %s
        ''', (empleado_id,))
        
        empleado = cursor.fetchone()
        conn.close()
        return dict(empleado) if empleado else None
    
    @staticmethod
    def obtener_por_cedula(cedula):
        """Obtener empleado por cédula"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM empleados WHERE cedula = %s', (cedula,))
        empleado = cursor.fetchone()
        conn.close()
        return dict(empleado) if empleado else None
    
    @staticmethod
    def listar_todos(activos_solo=True):
        """Listar todos los empleados"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT e.*, 
                   u.nombre_completo as supervisor_nombre
            FROM empleados e
            LEFT JOIN usuarios_sistema u ON e.supervisor_id = u.id
        '''
        
        if activos_solo:
            query += ' WHERE e.activo = 1'
        
        query += ' ORDER BY e.apellido, e.nombre'
        
        cursor.execute(query)
        empleados = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in empleados]
    
    @staticmethod
    def actualizar(empleado_id, datos):
        """Actualizar información del empleado"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        campos = []
        valores = []
        
        campos_permitidos = ['nombre', 'apellido', 'email_personal', 'telefono', 
                           'departamento', 'puesto', 'fecha_ingreso', 'supervisor_id', 'activo']
        
        for campo in campos_permitidos:
            if campo in datos:
                campos.append(f'{campo} = %s')
                valores.append(datos[campo])
        
        if campos:
            valores.append(empleado_id)
            query = f'UPDATE empleados SET {", ".join(campos)} WHERE id = %s'
            cursor.execute(query, valores)
            conn.commit()
        
        conn.close()
    
    @staticmethod
    def desactivar(empleado_id):
        """Desactivar empleado"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE empleados SET activo = 0 WHERE id = %s', (empleado_id,))
        conn.commit()
        conn.close()
    
    @staticmethod
    def obtener_historial_solicitudes(empleado_id):
        """Obtener historial de solicitudes del empleado"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.*, u.nombre_completo as solicitante
            FROM solicitudes s
            JOIN usuarios_sistema u ON s.solicitante_id = u.id
            WHERE s.empleado_id = %s
            ORDER BY s.fecha_solicitud DESC
        ''', (empleado_id,))
        
        solicitudes = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in solicitudes]
