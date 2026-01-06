"""
Aplicación Web de Gestión de Usuarios Corporativos
Sistema completo de solicitud, aprobación y ejecución de accesos
"""
from flask import Flask, render_template, render_template_string, request, redirect, url_for, flash, session, jsonify, send_file
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
from datetime import datetime, timedelta
from io import BytesIO
import os

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from database import get_db_connection, init_database, seed_initial_data
from models.solicitud import Solicitud
from models.empleado import Empleado
from models.acceso import Acceso
from models.utils import Bitacora, GeneradorPDF, Notificaciones
from email_service import EmailService

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'clave-secreta-super-segura-cambiar-en-produccion')
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Crear carpeta de uploads si no existe
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Error handlers globales
@app.errorhandler(500)
def internal_error(error):
    """Manejo de errores 500"""
    import traceback
    error_traceback = traceback.format_exc()
    print(f"❌ Internal Server Error:")
    print(error_traceback)
    
    # En desarrollo, mostrar el error completo
    if os.getenv('FLASK_ENV') == 'development':
        return f"<h1>Internal Server Error</h1><pre>{error_traceback}</pre>", 500
    
    # En producción, error genérico
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Error 500</title>
            <style>
                body { font-family: Arial; text-align: center; padding: 50px; }
                h1 { color: #dc3545; }
                .error-box { background: #f8d7da; padding: 20px; border-radius: 5px; max-width: 600px; margin: 20px auto; }
            </style>
        </head>
        <body>
            <h1>⚠️ Error Interno del Servidor</h1>
            <div class="error-box">
                <p>Lo sentimos, ha ocurrido un error interno.</p>
                <p>Por favor contacte al administrador del sistema.</p>
            </div>
            <p><a href="/">Volver al inicio</a></p>
        </body>
        </html>
    '''), 500

@app.errorhandler(404)
def not_found_error(error):
    """Manejo de errores 404"""
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Error 404</title>
            <style>
                body { font-family: Arial; text-align: center; padding: 50px; }
                h1 { color: #ffc107; }
            </style>
        </head>
        <body>
            <h1>404 - Página no encontrada</h1>
            <p><a href="/">Volver al inicio</a></p>
        </body>
        </html>
    '''), 404

# Decorador para requerir login
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Por favor inicie sesión primero', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Decorador para requerir rol específico
def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_role' not in session or session['user_role'] not in roles:
                flash('No tiene permisos para acceder a esta sección', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ==================== AUTENTICACIÓN ====================

@app.route('/')
def index():
    """Página de inicio - redirige al dashboard si está autenticado"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Inicio de sesión"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM usuarios_sistema WHERE username = %s AND activo = 1', (username,))
        user = cursor.fetchone()
        
        if user and check_password_hash(user['password_hash'], password):
            # Actualizar último acceso
            cursor.execute('UPDATE usuarios_sistema SET ultimo_acceso = %s WHERE id = %s', 
                         (datetime.now(), user['id']))
            conn.commit()
            
            # Guardar en sesión
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['user_role'] = user['rol']
            session['nombre_completo'] = user['nombre_completo']
            
            # Registrar en bitácora
            Bitacora.registrar(user['id'], 'Inicio de sesión', ip_address=request.remote_addr)
            
            conn.close()
            flash(f'Bienvenido, {user["nombre_completo"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            conn.close()
            flash('Usuario o contraseña incorrectos', 'danger')
    
    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    """Cerrar sesión"""
    if 'user_id' in session:
        Bitacora.registrar(session['user_id'], 'Cierre de sesión', ip_address=request.remote_addr)
    
    session.clear()
    flash('Sesión cerrada correctamente', 'info')
    return redirect(url_for('login'))

# ==================== DASHBOARD ====================

@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard principal según rol"""
    user_role = session.get('user_role')
    user_id = session.get('user_id')
    
    # Obtener estadísticas
    if user_role == 'RRHH':
        stats = Solicitud.obtener_estadisticas(rol_usuario='RRHH', usuario_id=user_id)
        solicitudes_pendientes = Solicitud.listar_por_estado('pendiente', 'RRHH', user_id)
    else:
        stats = Solicitud.obtener_estadisticas()
        solicitudes_pendientes = []
    
    # Solicitudes que requieren acción según rol
    if user_role == 'Supervisor':
        solicitudes_accion = Solicitud.listar_por_estado('pendiente')
    elif user_role == 'Gerente':
        solicitudes_accion = Solicitud.listar_por_estado('aprobado_supervisor')
    elif user_role == 'Tecnologia':
        solicitudes_accion = Solicitud.listar_por_estado('aprobado_gerente')
    elif user_role == 'RRHH':
        solicitudes_accion = solicitudes_pendientes
    else:
        solicitudes_accion = []
    
    # Actividad reciente
    actividad_reciente = Bitacora.obtener_recientes(10)
    
    return render_template('dashboard/index.html',
                         stats=stats,
                         solicitudes_accion=solicitudes_accion[:5],
                         actividad_reciente=actividad_reciente)

# ==================== EMPLEADOS ====================

@app.route('/empleados')
@login_required
@role_required('RRHH', 'Administrador')
def empleados_lista():
    """Listar empleados"""
    empleados = Empleado.listar_todos()
    return render_template('empleados/lista.html', empleados=empleados)

@app.route('/empleados/nuevo', methods=['GET', 'POST'])
@login_required
@role_required('RRHH', 'Administrador')
def empleado_nuevo():
    """Crear nuevo empleado"""
    if request.method == 'POST':
        try:
            cedula = request.form.get('cedula')
            nombre = request.form.get('nombre')
            apellido = request.form.get('apellido')
            email_personal = request.form.get('email_personal')
            telefono = request.form.get('telefono')
            departamento = request.form.get('departamento')
            puesto = request.form.get('puesto')
            fecha_ingreso = request.form.get('fecha_ingreso')
            supervisor_id = request.form.get('supervisor_id') or None
            
            # Verificar si ya existe
            if Empleado.obtener_por_cedula(cedula):
                flash('Ya existe un empleado con esa cédula', 'danger')
                return redirect(url_for('empleado_nuevo'))
            
            empleado_id = Empleado.crear(
                cedula, nombre, apellido, email_personal, telefono,
                departamento, puesto, fecha_ingreso, supervisor_id
            )
            
            Bitacora.registrar(session['user_id'], 'Empleado creado', 
                             f'Empleado: {nombre} {apellido} (ID: {empleado_id})')
            
            flash('Empleado creado exitosamente', 'success')
            return redirect(url_for('empleados_lista'))
            
        except Exception as e:
            flash(f'Error al crear empleado: {str(e)}', 'danger')
    
    # Obtener supervisores para el select
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, nombre_completo FROM usuarios_sistema 
        WHERE rol IN ('Supervisor', 'Gerente') AND activo = 1
        ORDER BY nombre_completo
    ''')
    supervisores = cursor.fetchall()
    conn.close()
    
    return render_template('empleados/nuevo.html', supervisores=supervisores)

@app.route('/empleados/<int:empleado_id>')
@login_required
def empleado_detalle(empleado_id):
    """Ver detalle de empleado"""
    empleado = Empleado.obtener_por_id(empleado_id)
    if not empleado:
        flash('Empleado no encontrado', 'danger')
        return redirect(url_for('empleados_lista'))
    
    historial = Empleado.obtener_historial_solicitudes(empleado_id)
    
    return render_template('empleados/detalle.html', 
                         empleado=empleado, 
                         historial=historial)

@app.route('/empleados/<int:empleado_id>/editar', methods=['GET', 'POST'])
@login_required
@role_required('RRHH', 'Administrador')
def empleado_editar(empleado_id):
    """Editar empleado"""
    empleado = Empleado.obtener_por_id(empleado_id)
    if not empleado:
        flash('Empleado no encontrado', 'danger')
        return redirect(url_for('empleados_lista'))
    
    if request.method == 'POST':
        try:
            datos = {
                'nombre': request.form.get('nombre'),
                'apellido': request.form.get('apellido'),
                'email_personal': request.form.get('email_personal'),
                'telefono': request.form.get('telefono'),
                'departamento': request.form.get('departamento'),
                'puesto': request.form.get('puesto'),
                'fecha_ingreso': request.form.get('fecha_ingreso'),
                'supervisor_id': request.form.get('supervisor_id') or None
            }
            
            Empleado.actualizar(empleado_id, datos)
            
            Bitacora.registrar(session['user_id'], 'Empleado actualizado',
                             f'Empleado ID: {empleado_id}')
            
            flash('Empleado actualizado exitosamente', 'success')
            return redirect(url_for('empleado_detalle', empleado_id=empleado_id))
            
        except Exception as e:
            flash(f'Error al actualizar empleado: {str(e)}', 'danger')
    
    # Obtener supervisores
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, nombre_completo FROM usuarios_sistema 
        WHERE rol IN ('Supervisor', 'Gerente') AND activo = 1
        ORDER BY nombre_completo
    ''')
    supervisores = cursor.fetchall()
    conn.close()
    
    return render_template('empleados/editar.html', 
                         empleado=empleado, 
                         supervisores=supervisores)

# ==================== SOLICITUDES ====================

@app.route('/solicitudes')
@login_required
def solicitudes_lista():
    """Listar solicitudes"""
    estado = request.args.get('estado')
    user_role = session.get('user_role')
    user_id = session.get('user_id')
    
    if estado:
        solicitudes = Solicitud.listar_por_estado(estado, user_role, user_id)
    else:
        solicitudes = Solicitud.listar_por_estado(None, user_role, user_id)
    
    return render_template('solicitudes/lista.html', 
                         solicitudes=solicitudes,
                         estado_filtro=estado)

@app.route('/solicitudes/nueva', methods=['GET', 'POST'])
@login_required
@role_required('RRHH', 'Supervisor', 'Administrador')
def solicitud_nueva():
    """Crear nueva solicitud"""
    if request.method == 'POST':
        try:
            # Verificar si se está creando un nuevo empleado o usando uno existente
            modo_creacion = request.form.get('modo_creacion', 'nuevo')
            
            if modo_creacion == 'nuevo':
                # Crear nuevo empleado
                cedula = request.form.get('cedula')
                codigo_empleado = request.form.get('codigo_empleado', '')
                nombre = request.form.get('nombre')
                apellido = request.form.get('apellido')
                email_personal = request.form.get('email_personal', '')
                telefono = request.form.get('telefono', '')
                departamento = request.form.get('departamento')
                puesto = request.form.get('puesto')
                fecha_ingreso = request.form.get('fecha_ingreso')
                supervisor_id = request.form.get('supervisor_id') or None
                
                # Verificar si ya existe por cédula
                empleado_existente = Empleado.obtener_por_cedula(cedula)
                if empleado_existente:
                    empleado_id = empleado_existente['id']
                    flash(f'Empleado ya existía con cédula {cedula}, se usó el registro existente', 'info')
                else:
                    # Crear nuevo empleado
                    empleado_id = Empleado.crear(
                        cedula, nombre, apellido, email_personal, telefono,
                        departamento, puesto, fecha_ingreso, supervisor_id
                    )
                    Bitacora.registrar(session['user_id'], 'Empleado creado desde solicitud',
                                     f'Empleado: {nombre} {apellido} (Cédula: {cedula})',
                                     None, request.remote_addr)
            else:
                # Usar empleado existente
                empleado_id = request.form.get('empleado_id')
            
            tipo_accion = request.form.get('tipo_accion')
            comentarios = request.form.get('comentarios', '')
            prioridad = request.form.get('prioridad', 'normal')
            
            # Crear solicitud
            solicitud_id = Solicitud.crear(
                empleado_id, tipo_accion, session['user_id'], 
                comentarios, prioridad
            )
            
            # Procesar accesos
            accesos_seleccionados = request.form.getlist('accesos[]')
            for acceso_tipo in accesos_seleccionados:
                detalle = request.form.get(f'detalle_{acceso_tipo}', '')
                temporal = request.form.get(f'temporal_{acceso_tipo}') == 'on'
                fecha_venc = request.form.get(f'vencimiento_{acceso_tipo}') or None
                
                Acceso.agregar_acceso(solicitud_id, acceso_tipo, detalle, temporal, fecha_venc)
            
            # Registrar en bitácora
            Bitacora.registrar(session['user_id'], 'Solicitud creada',
                             f'Solicitud #{solicitud_id} para empleado ID {empleado_id}',
                             solicitud_id, request.remote_addr)
            
            # Notificar
            solicitud_data = Solicitud.obtener_por_id(solicitud_id)
            Notificaciones.notificar_nueva_solicitud(solicitud_data)
            
            flash('Solicitud creada exitosamente', 'success')
            return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))
            
        except Exception as e:
            flash(f'Error al crear solicitud: {str(e)}', 'danger')
    
    # Obtener empleados activos
    empleados = Empleado.listar_todos(activos_solo=True)
    tipos_acceso = Acceso.TIPOS_ACCESO
    
    # Obtener supervisores para el select
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, nombre_completo FROM usuarios_sistema 
        WHERE rol IN ('Supervisor', 'Gerente') AND activo = 1
        ORDER BY nombre_completo
    ''')
    supervisores = cursor.fetchall()
    conn.close()
    
    return render_template('solicitudes/nueva.html',
                         empleados=empleados,
                         tipos_acceso=tipos_acceso,
                         supervisores=supervisores)

@app.route('/solicitudes/<int:solicitud_id>')
@login_required
def solicitud_detalle(solicitud_id):
    """Ver detalle de solicitud"""
    solicitud = Solicitud.obtener_por_id(solicitud_id)
    if not solicitud:
        flash('Solicitud no encontrada', 'danger')
        return redirect(url_for('solicitudes_lista'))
    
    accesos = Acceso.obtener_por_solicitud(solicitud_id)
    bitacora = Bitacora.obtener_por_solicitud(solicitud_id)
    
    return render_template('solicitudes/detalle.html',
                         solicitud=solicitud,
                         accesos=accesos,
                         bitacora=bitacora,
                         tipos_acceso=Acceso.TIPOS_ACCESO)

@app.route('/solicitudes/<int:solicitud_id>/aprobar_supervisor', methods=['POST'])
@login_required
@role_required('Supervisor', 'Administrador')
def solicitud_aprobar_supervisor(solicitud_id):
    """Aprobar solicitud como supervisor"""
    try:
        solicitud = Solicitud.obtener_por_id(solicitud_id)
        if not solicitud or solicitud['estado'] != 'pendiente':
            flash('Solicitud no disponible para aprobación', 'danger')
            return redirect(url_for('solicitudes_lista'))
        
        comentarios = request.form.get('comentarios', '')
        firma = f"{session['nombre_completo']} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        # Aprobar/rechazar accesos individualmente
        accesos = Acceso.obtener_por_solicitud(solicitud_id)
        for acceso in accesos:
            accion = request.form.get(f'acceso_{acceso["id"]}')
            if accion == 'aprobar':
                Acceso.aprobar_acceso(acceso['id'])
            elif accion == 'rechazar':
                Acceso.rechazar_acceso(acceso['id'])
        
        # Actualizar solicitud
        Solicitud.actualizar_estado(solicitud_id, 'aprobado_supervisor')
        Solicitud.agregar_comentario(solicitud_id, 'Supervisor', comentarios)
        Solicitud.agregar_firma(solicitud_id, 'Supervisor', firma)
        
        # Registrar aprobación
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO aprobaciones (solicitud_id, usuario_id, rol_aprobador, accion, comentarios)
            VALUES (?, ?, ?, ?, ?)
        ''', (solicitud_id, session['user_id'], 'Supervisor', 'aprobado', comentarios))
        conn.commit()
        conn.close()
        
        # Bitácora
        Bitacora.registrar(session['user_id'], 'Solicitud aprobada por Supervisor',
                         f'Solicitud #{solicitud_id}', solicitud_id, request.remote_addr)
        
        # Notificar
        solicitud_data = Solicitud.obtener_por_id(solicitud_id)
        Notificaciones.notificar_aprobacion_supervisor(solicitud_data)
        
        flash('Solicitud aprobada exitosamente', 'success')
        return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))
        
    except Exception as e:
        flash(f'Error al aprobar solicitud: {str(e)}', 'danger')
        return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))

@app.route('/solicitudes/<int:solicitud_id>/aprobar_gerente', methods=['POST'])
@login_required
@role_required('Gerente', 'Administrador')
def solicitud_aprobar_gerente(solicitud_id):
    """Aprobar solicitud como gerente"""
    try:
        solicitud = Solicitud.obtener_por_id(solicitud_id)
        if not solicitud or solicitud['estado'] != 'aprobado_supervisor':
            flash('Solicitud no disponible para aprobación de gerencia', 'danger')
            return redirect(url_for('solicitudes_lista'))
        
        comentarios = request.form.get('comentarios', '')
        firma = f"{session['nombre_completo']} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        # Actualizar solicitud
        Solicitud.actualizar_estado(solicitud_id, 'aprobado_gerente')
        Solicitud.agregar_comentario(solicitud_id, 'Gerente', comentarios)
        Solicitud.agregar_firma(solicitud_id, 'Gerente', firma)
        
        # Registrar aprobación
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO aprobaciones (solicitud_id, usuario_id, rol_aprobador, accion, comentarios)
            VALUES (?, ?, ?, ?, ?)
        ''', (solicitud_id, session['user_id'], 'Gerente', 'aprobado', comentarios))
        conn.commit()
        conn.close()
        
        # Bitácora
        Bitacora.registrar(session['user_id'], 'Solicitud aprobada por Gerente',
                         f'Solicitud #{solicitud_id}', solicitud_id, request.remote_addr)
        
        # Notificar
        solicitud_data = Solicitud.obtener_por_id(solicitud_id)
        Notificaciones.notificar_aprobacion_gerente(solicitud_data)
        
        flash('Solicitud aprobada exitosamente. Notificación enviada a TI.', 'success')
        return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))
        
    except Exception as e:
        flash(f'Error al aprobar solicitud: {str(e)}', 'danger')
        return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))

@app.route('/solicitudes/<int:solicitud_id>/rechazar', methods=['POST'])
@login_required
@role_required('Supervisor', 'Gerente', 'Administrador')
def solicitud_rechazar(solicitud_id):
    """Rechazar solicitud"""
    try:
        motivo = request.form.get('motivo', 'No especificado')
        
        Solicitud.actualizar_estado(solicitud_id, 'rechazado')
        Solicitud.agregar_comentario(solicitud_id, session['user_role'], motivo)
        
        # Registrar rechazo
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO aprobaciones (solicitud_id, usuario_id, rol_aprobador, accion, comentarios)
            VALUES (?, ?, ?, ?, ?)
        ''', (solicitud_id, session['user_id'], session['user_role'], 'rechazado', motivo))
        conn.commit()
        conn.close()
        
        # Bitácora
        Bitacora.registrar(session['user_id'], 'Solicitud rechazada',
                         f'Solicitud #{solicitud_id}. Motivo: {motivo}', 
                         solicitud_id, request.remote_addr)
        
        # Notificar
        solicitud_data = Solicitud.obtener_por_id(solicitud_id)
        Notificaciones.notificar_rechazo(solicitud_data, motivo)
        
        flash('Solicitud rechazada', 'warning')
        return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))
        
    except Exception as e:
        flash(f'Error al rechazar solicitud: {str(e)}', 'danger')
        return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))

@app.route('/solicitudes/<int:solicitud_id>/ejecutar', methods=['POST'])
@login_required
@role_required('Tecnologia', 'Administrador')
def solicitud_ejecutar(solicitud_id):
    """Ejecutar accesos de solicitud (TI)"""
    try:
        solicitud = Solicitud.obtener_por_id(solicitud_id)
        if not solicitud or solicitud['estado'] != 'aprobado_gerente':
            flash('Solicitud no disponible para ejecución', 'danger')
            return redirect(url_for('solicitudes_lista'))
        
        accesos = Acceso.obtener_por_solicitud(solicitud_id)
        
        # Marcar accesos como ejecutados
        for acceso in accesos:
            if acceso['aprobado']:
                notas = request.form.get(f'notas_{acceso["id"]}', '')
                ejecutado = request.form.get(f'ejecutado_{acceso["id"]}') == 'on'
                
                if ejecutado:
                    Acceso.marcar_ejecutado(acceso['id'], notas)
        
        # Verificar si todos están ejecutados
        if Acceso.verificar_todos_ejecutados(solicitud_id):
            Solicitud.actualizar_estado(solicitud_id, 'ejecutado')
            
            # Cerrar solicitud automáticamente
            Solicitud.actualizar_estado(solicitud_id, 'cerrado')
            
            # Bitácora
            Bitacora.registrar(session['user_id'], 'Solicitud completada',
                             f'Solicitud #{solicitud_id} - Todos los accesos ejecutados',
                             solicitud_id, request.remote_addr)
            
            # Notificar
            solicitud_data = Solicitud.obtener_por_id(solicitud_id)
            Notificaciones.notificar_completado(solicitud_data)
            
            flash('Solicitud completada exitosamente', 'success')
        else:
            Solicitud.actualizar_estado(solicitud_id, 'en_ejecucion')
            flash('Progreso guardado. Aún hay accesos pendientes de ejecutar.', 'info')
        
        comentarios_ti = request.form.get('comentarios', '')
        if comentarios_ti:
            Solicitud.agregar_comentario(solicitud_id, 'Tecnologia', comentarios_ti)
        
        return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))
        
    except Exception as e:
        flash(f'Error al ejecutar solicitud: {str(e)}', 'danger')
        return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))

@app.route('/solicitudes/<int:solicitud_id>/pdf')
@login_required
def solicitud_generar_pdf(solicitud_id):
    """Generar PDF de solicitud"""
    try:
        solicitud = Solicitud.obtener_por_id(solicitud_id)
        if not solicitud:
            flash('Solicitud no encontrada', 'danger')
            return redirect(url_for('solicitudes_lista'))
        
        accesos = Acceso.obtener_por_solicitud(solicitud_id)
        
        pdf_buffer = GeneradorPDF.generar_solicitud(solicitud, accesos)
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'solicitud_{solicitud_id}.pdf'
        )
        
    except Exception as e:
        flash(f'Error al generar PDF: {str(e)}', 'danger')
        return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))

# ==================== REPORTES ====================

@app.route('/reportes')
@login_required
@role_required('Gerente', 'Administrador')
def reportes():
    """Página de reportes"""
    return render_template('reportes/index.html')

@app.route('/reportes/estadisticas')
@login_required
@role_required('Gerente', 'Administrador')
def reportes_estadisticas():
    """Reportes estadísticos"""
    stats = Solicitud.obtener_estadisticas()
    
    # Estadísticas adicionales
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Solicitudes por mes
    cursor.execute('''
        SELECT strftime('%Y-%m', fecha_solicitud) as mes,
               COUNT(*) as total
        FROM solicitudes
        GROUP BY mes
        ORDER BY mes DESC
        LIMIT 12
    ''')
    por_mes = [dict(row) for row in cursor.fetchall()]
    
    # Tiempo promedio de aprobación
    cursor.execute('''
        SELECT AVG(julianday(fecha_aprobacion_gerente) - julianday(fecha_solicitud)) as dias_promedio
        FROM solicitudes
        WHERE fecha_aprobacion_gerente IS NOT NULL
    ''')
    tiempo_promedio = cursor.fetchone()['dias_promedio'] or 0
    
    conn.close()
    
    return render_template('reportes/estadisticas.html',
                         stats=stats,
                         por_mes=por_mes,
                         tiempo_promedio=round(tiempo_promedio, 1))

@app.route('/reportes/bitacora')
@login_required
@role_required('Administrador')
def reportes_bitacora():
    """Ver bitácora completa"""
    limite = int(request.args.get('limite', 100))
    bitacora = Bitacora.obtener_recientes(limite)
    
    return render_template('reportes/bitacora.html', bitacora=bitacora)

@app.route('/reportes/exportar/solicitudes')
@login_required
@role_required('Gerente', 'Administrador')
def reportes_exportar_solicitudes():
    """Exportar solicitudes a Excel"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from io import BytesIO
    from datetime import datetime
    
    # Obtener todas las solicitudes
    solicitudes = Solicitud.listar_por_estado()
    
    # Crear workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Solicitudes"
    
    # Estilos
    header_fill = PatternFill(start_color="1a1a2e", end_color="1a1a2e", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=12)
    
    # Headers
    headers = ['ID', 'Empleado', 'Cédula', 'Departamento', 'Puesto', 'Tipo', 'Estado', 
               'Solicitante', 'Fecha Solicitud', 'Prioridad']
    ws.append(headers)
    
    # Aplicar estilo a headers
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Datos
    for sol in solicitudes:
        ws.append([
            sol['id'],
            sol['nombre_empleado'],
            sol.get('cedula', 'N/A'),
            sol.get('departamento', 'N/A'),
            sol.get('puesto', 'N/A'),
            sol['tipo_accion'],
            sol['estado'],
            sol['solicitante'],
            sol['fecha_solicitud'][:10] if sol['fecha_solicitud'] else '',
            sol['prioridad']
        ])
    
    # Ajustar anchos de columna
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Guardar en buffer
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return send_file(
        buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'solicitudes_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    )

@app.route('/reportes/exportar/empleados')
@login_required
@role_required('RRHH', 'Gerente', 'Administrador')
def reportes_exportar_empleados():
    """Exportar empleados a Excel"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from io import BytesIO
    from datetime import datetime
    
    # Obtener todos los empleados
    empleados = Empleado.listar_todos(activos_solo=False)
    
    # Crear workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Empleados"
    
    # Estilos
    header_fill = PatternFill(start_color="06b6d4", end_color="06b6d4", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=12)
    
    # Headers
    headers = ['ID', 'Cédula', 'Nombres', 'Apellidos', 'Email', 'Teléfono', 
               'Departamento', 'Puesto', 'Fecha Ingreso', 'Supervisor', 'Estado']
    ws.append(headers)
    
    # Aplicar estilo a headers
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Datos
    for emp in empleados:
        ws.append([
            emp['id'],
            emp['cedula'],
            emp['nombre'],
            emp['apellido'],
            emp.get('email_personal', 'N/A'),
            emp.get('telefono', 'N/A'),
            emp['departamento'],
            emp['puesto'],
            emp['fecha_ingreso'],
            emp.get('supervisor_nombre', 'N/A'),
            'Activo' if emp['activo'] else 'Inactivo'
        ])
    
    # Ajustar anchos de columna
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Guardar en buffer
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return send_file(
        buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'empleados_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    )

@app.route('/reportes/exportar/bitacora')
@login_required
@role_required('Administrador')
def reportes_exportar_bitacora():
    """Exportar bitácora a Excel"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from io import BytesIO
    from datetime import datetime
    
    # Obtener bitácora
    bitacora = Bitacora.obtener_recientes(500)
    
    # Crear workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Bitácora"
    
    # Estilos
    header_fill = PatternFill(start_color="10b981", end_color="10b981", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=12)
    
    # Headers
    headers = ['ID', 'Fecha/Hora', 'Usuario', 'Rol', 'Acción', 'Descripción', 
               'Solicitud ID', 'IP']
    ws.append(headers)
    
    # Aplicar estilo a headers
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Datos
    for reg in bitacora:
        ws.append([
            reg['id'],
            reg['fecha_hora'],
            reg['nombre_completo'],
            reg['rol'],
            reg['accion'],
            reg.get('descripcion', ''),
            reg.get('solicitud_id', ''),
            reg.get('ip_address', '')
        ])
    
    # Ajustar anchos de columna
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Guardar en buffer
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    return send_file(
        buffer,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'bitacora_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    )

# ==================== API JSON ====================

@app.route('/api/solicitudes/<int:solicitud_id>')
@login_required
def api_solicitud(solicitud_id):
    """API: Obtener datos de solicitud en JSON"""
    solicitud = Solicitud.obtener_por_id(solicitud_id)
    if not solicitud:
        return jsonify({'error': 'No encontrado'}), 404
    
    accesos = Acceso.obtener_por_solicitud(solicitud_id)
    
    return jsonify({
        'solicitud': dict(solicitud),
        'accesos': accesos
    })

@app.route('/api/empleados/buscar')
@login_required
def api_buscar_empleado():
    """API: Buscar empleado por cédula"""
    cedula = request.args.get('cedula')
    empleado = Empleado.obtener_por_cedula(cedula)
    
    if empleado:
        return jsonify(empleado)
    else:
        return jsonify({'error': 'No encontrado'}), 404

# ==================== ADMINISTRACIÓN ====================

@app.route('/admin/usuarios')
@login_required
@role_required('Administrador')
def admin_usuarios():
    """Gestión de usuarios del sistema"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM usuarios_sistema ORDER BY nombre_completo')
    usuarios = cursor.fetchall()
    conn.close()
    
    return render_template('dashboard/admin_usuarios.html', 
                         usuarios=[dict(u) for u in usuarios])

@app.route('/admin/usuarios/crear', methods=['POST'])
@login_required
@role_required('Administrador')
def admin_crear_usuario():
    """Crear nuevo usuario del sistema"""
    try:
        username = request.form.get('username')
        password = request.form.get('password')
        nombre_completo = request.form.get('nombre_completo')
        email = request.form.get('email')
        rol = request.form.get('rol')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO usuarios_sistema (username, password_hash, nombre_completo, email, rol)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, generate_password_hash(password), nombre_completo, email, rol))
        conn.commit()
        conn.close()
        
        Bitacora.registrar(session['user_id'], 'Usuario creado',
                         f'Nuevo usuario: {username} ({rol})')
        
        flash('Usuario creado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al crear usuario: {str(e)}', 'danger')
    
    return redirect(url_for('admin_usuarios'))

@app.route('/admin/usuarios/<int:usuario_id>/desactivar', methods=['POST'])
@login_required
@role_required('Administrador')
def admin_desactivar_usuario(usuario_id):
    """Desactivar usuario del sistema"""
    try:
        # No permitir desactivar el propio usuario
        if usuario_id == session['user_id']:
            flash('No puedes desactivar tu propio usuario', 'danger')
            return redirect(url_for('admin_usuarios'))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Obtener info del usuario antes de desactivar
        cursor.execute('SELECT username, nombre_completo FROM usuarios_sistema WHERE id = %s', (usuario_id,))
        usuario = cursor.fetchone()
        
        if not usuario:
            flash('Usuario no encontrado', 'danger')
            conn.close()
            return redirect(url_for('admin_usuarios'))
        
        # Desactivar usuario
        cursor.execute('UPDATE usuarios_sistema SET activo = 0 WHERE id = %s', (usuario_id,))
        conn.commit()
        conn.close()
        
        Bitacora.registrar(session['user_id'], 'Usuario desactivado',
                         f'Usuario desactivado: {usuario["username"]} - {usuario["nombre_completo"]}',
                         None, request.remote_addr)
        
        flash(f'Usuario {usuario["username"]} desactivado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al desactivar usuario: {str(e)}', 'danger')
    
    return redirect(url_for('admin_usuarios'))

@app.route('/admin/usuarios/<int:usuario_id>/activar', methods=['POST'])
@login_required
@role_required('Administrador')
def admin_activar_usuario(usuario_id):
    """Activar usuario del sistema"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT username FROM usuarios_sistema WHERE id = %s', (usuario_id,))
        usuario = cursor.fetchone()
        
        if not usuario:
            flash('Usuario no encontrado', 'danger')
            conn.close()
            return redirect(url_for('admin_usuarios'))
        
        cursor.execute('UPDATE usuarios_sistema SET activo = 1 WHERE id = %s', (usuario_id,))
        conn.commit()
        conn.close()
        
        Bitacora.registrar(session['user_id'], 'Usuario activado',
                         f'Usuario activado: {usuario["username"]}',
                         None, request.remote_addr)
        
        flash(f'Usuario {usuario["username"]} activado exitosamente', 'success')
    except Exception as e:
        flash(f'Error al activar usuario: {str(e)}', 'danger')
    
    return redirect(url_for('admin_usuarios'))

@app.route('/admin/usuarios/<int:usuario_id>/eliminar', methods=['POST'])
@login_required
@role_required('Administrador')
def admin_eliminar_usuario(usuario_id):
    """Eliminar permanentemente usuario del sistema"""
    try:
        # No permitir eliminar el propio usuario
        if usuario_id == session['user_id']:
            flash('No puedes eliminar tu propio usuario', 'danger')
            return redirect(url_for('admin_usuarios'))
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT username FROM usuarios_sistema WHERE id = %s', (usuario_id,))
        usuario = cursor.fetchone()
        
        if not usuario:
            flash('Usuario no encontrado', 'danger')
            conn.close()
            return redirect(url_for('admin_usuarios'))
        
        # Eliminar usuario
        cursor.execute('DELETE FROM usuarios_sistema WHERE id = %s', (usuario_id,))
        conn.commit()
        conn.close()
        
        Bitacora.registrar(session['user_id'], 'Usuario eliminado',
                         f'Usuario eliminado permanentemente: {usuario["username"]}',
                         None, request.remote_addr)
        
        flash(f'Usuario {usuario["username"]} eliminado permanentemente', 'warning')
    except Exception as e:
        flash(f'Error al eliminar usuario: {str(e)}', 'danger')
    
    return redirect(url_for('admin_usuarios'))

# ==================== EXPORTACIÓN A EXCEL ====================

@app.route('/exportar/solicitudes')
@login_required
def exportar_solicitudes_excel():
    """Exportar solicitudes a Excel"""
    try:
        # Obtener solicitudes
        user_role = session.get('user_role')
        user_id = session.get('user_id')
        
        if user_role == 'RRHH':
            solicitudes = Solicitud.listar_por_estado(None, 'RRHH', user_id)
        else:
            solicitudes = Solicitud.listar_por_estado()
        
        # Crear workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Solicitudes"
        
        # Estilos
        header_fill = PatternFill(start_color="1a1a2e", end_color="1a1a2e", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True, size=12)
        header_alignment = Alignment(horizontal="center", vertical="center")
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Encabezados
        headers = ['ID', 'Empleado', 'Departamento', 'Tipo', 'Estado', 'Solicitante', 'Fecha', 'Prioridad']
        ws.append(headers)
        
        # Aplicar estilo a encabezados
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = border
        
        # Datos
        for sol in solicitudes:
            ws.append([
                sol['id'],
                sol['nombre_empleado'],
                sol['departamento'],
                sol['tipo_accion'],
                sol['estado'],
                sol['solicitante'],
                sol['fecha_solicitud'][:10],
                sol['prioridad']
            ])
        
        # Aplicar bordes a todas las celdas de datos
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for cell in row:
                cell.border = border
                cell.alignment = Alignment(vertical="center")
        
        # Ajustar ancho de columnas
        column_widths = [8, 25, 20, 15, 18, 25, 12, 12]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[chr(64 + i)].width = width
        
        # Guardar en BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        filename = f'solicitudes_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        
        Bitacora.registrar(session['user_id'], 'Exportación a Excel',
                         f'Exportadas {len(solicitudes)} solicitudes',
                         None, request.remote_addr)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        flash(f'Error al exportar: {str(e)}', 'danger')
        return redirect(url_for('solicitudes_lista'))

@app.route('/exportar/empleados')
@login_required
@role_required('RRHH', 'Gerente', 'Administrador')
def exportar_empleados_excel():
    """Exportar empleados a Excel"""
    try:
        empleados = Empleado.listar_todos(activos_solo=False)
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Empleados"
        
        # Estilos
        header_fill = PatternFill(start_color="10b981", end_color="10b981", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True, size=12)
        header_alignment = Alignment(horizontal="center", vertical="center")
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Encabezados
        headers = ['ID', 'Cédula', 'Nombres', 'Apellidos', 'Email', 'Teléfono', 
                   'Departamento', 'Puesto', 'Fecha Ingreso', 'Supervisor', 'Estado']
        ws.append(headers)
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = border
        
        # Datos
        for emp in empleados:
            ws.append([
                emp['id'],
                emp['cedula'],
                emp['nombre'],
                emp['apellido'],
                emp['email_personal'] or '',
                emp['telefono'] or '',
                emp['departamento'],
                emp['puesto'],
                emp['fecha_ingreso'],
                emp['supervisor_nombre'] or 'Sin supervisor',
                'Activo' if emp['activo'] else 'Inactivo'
            ])
        
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for cell in row:
                cell.border = border
                cell.alignment = Alignment(vertical="center")
        
        # Ajustar anchos
        column_widths = [6, 15, 15, 15, 25, 15, 18, 25, 12, 20, 10]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[chr(64 + i)].width = width
        
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        filename = f'empleados_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        
        Bitacora.registrar(session['user_id'], 'Exportación a Excel',
                         f'Exportados {len(empleados)} empleados')
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        flash(f'Error al exportar: {str(e)}', 'danger')
        return redirect(url_for('empleados_lista'))

@app.route('/exportar/bitacora')
@login_required
@role_required('Administrador')
def exportar_bitacora_excel():
    """Exportar bitácora a Excel"""
    try:
        bitacora = Bitacora.obtener_recientes(1000)  # Últimos 1000 registros
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Bitácora"
        
        header_fill = PatternFill(start_color="f59e0b", end_color="f59e0b", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True, size=12)
        header_alignment = Alignment(horizontal="center", vertical="center")
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        headers = ['Fecha/Hora', 'Usuario', 'Rol', 'Acción', 'Descripción', 'IP']
        ws.append(headers)
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = border
        
        for reg in bitacora:
            ws.append([
                reg['fecha_hora'],
                reg['nombre_completo'],
                reg['rol'],
                reg['accion'],
                reg['descripcion'] or '',
                reg['ip_address'] or ''
            ])
        
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for cell in row:
                cell.border = border
                cell.alignment = Alignment(vertical="center")
        
        column_widths = [18, 25, 15, 30, 40, 15]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[chr(64 + i)].width = width
        
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        filename = f'bitacora_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        
        Bitacora.registrar(session['user_id'], 'Exportación a Excel',
                         f'Exportados {len(bitacora)} registros de bitácora')
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        flash(f'Error al exportar: {str(e)}', 'danger')
        return redirect(url_for('reportes_bitacora'))

# ==================== INICIALIZACIÓN ====================

if __name__ == '__main__':
    # Inicializar base de datos
    init_database()
    seed_initial_data()
    
    # Iniciar aplicación
    print("\n" + "="*60)
    print("  SISTEMA DE GESTIÓN DE USUARIOS CORPORATIVOS")
    print("="*60)
    print("\nUsuarios de prueba:")
    print("  - admin / admin123 (Administrador)")
    print("  - rrhh01 / rrhh123 (RRHH)")
    print("  - supervisor01 / super123 (Supervisor)")
    print("  - gerente01 / gerente123 (Gerente)")
    print("  - ti01 / ti123 (Tecnología/TI)")
    print("\nAcceso: http://127.0.0.1:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

# ==================== ENVÍO DE CORREOS ====================

@app.route('/solicitudes/<int:solicitud_id>/enviar-pdf', methods=['POST'])
@login_required
def solicitud_enviar_pdf(solicitud_id):
    """Enviar PDF de solicitud por correo"""
    try:
        # Verificar configuración SMTP
        if not EmailService.is_configured():
            flash('El servicio de correo no está configurado. Contacta al administrador.', 'warning')
            return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))
        
        # Obtener solicitud
        solicitud = Solicitud.obtener_por_id(solicitud_id)
        if not solicitud:
            flash('Solicitud no encontrada', 'danger')
            return redirect(url_for('solicitudes_lista'))
        
        # Obtener empleado
        empleado = Empleado.obtener_por_id(solicitud['empleado_id'])
        
        # Obtener destinatarios del formulario
        destinatarios_form = request.form.getlist('destinatarios')
        email_adicional = request.form.get('email_adicional', '').strip()
        
        destinatarios = []
        
        # Mapeo de destinatarios
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if 'empleado' in destinatarios_form and empleado.get('email_personal'):
            destinatarios.append(empleado['email_personal'])
        
        if 'solicitante' in destinatarios_form:
            cursor.execute('SELECT email FROM usuarios_sistema WHERE id = %s', (solicitud['solicitante_id'],))
            result = cursor.fetchone()
            if result and result['email']:
                destinatarios.append(result['email'])
        
        if 'supervisor' in destinatarios_form and solicitud.get('supervisor_aprobador_id'):
            cursor.execute('SELECT email FROM usuarios_sistema WHERE id = %s', (solicitud['supervisor_aprobador_id'],))
            result = cursor.fetchone()
            if result and result['email']:
                destinatarios.append(result['email'])
        
        if 'gerente' in destinatarios_form and solicitud.get('gerente_aprobador_id'):
            cursor.execute('SELECT email FROM usuarios_sistema WHERE id = %s', (solicitud['gerente_aprobador_id'],))
            result = cursor.fetchone()
            if result and result['email']:
                destinatarios.append(result['email'])
        
        if 'tecnologia' in destinatarios_form and solicitud.get('tecnologia_ejecutor_id'):
            cursor.execute('SELECT email FROM usuarios_sistema WHERE id = %s', (solicitud['tecnologia_ejecutor_id'],))
            result = cursor.fetchone()
            if result and result['email']:
                destinatarios.append(result['email'])
        
        conn.close()
        
        # Agregar email adicional si existe
        if email_adicional and '@' in email_adicional:
            destinatarios.append(email_adicional)
        
        # Validar que haya destinatarios
        if not destinatarios:
            flash('Debes seleccionar al menos un destinatario con email válido', 'warning')
            return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))
        
        # Generar PDF temporalmente
        pdf_generator = GeneradorPDF()
        pdf_buffer = pdf_generator.generar_solicitud(solicitud_id)
        
        # Guardar PDF temporalmente
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(pdf_buffer.getvalue())
            pdf_path = tmp_file.name
        
        # Enviar correo
        empleado_nombre = f"{empleado['nombre']} {empleado['apellido']}"
        success, message = EmailService.send_solicitud_pdf(
            solicitud_id=solicitud_id,
            empleado_nombre=empleado_nombre,
            destinatarios=destinatarios,
            pdf_path=pdf_path,
            tipo_notificacion=request.form.get('tipo_notificacion', 'creacion')
        )
        
        # Eliminar PDF temporal
        os.unlink(pdf_path)
        
        # Registrar en bitácora
        if success:
            Bitacora.registrar(
                session['user_id'],
                'PDF enviado por correo',
                f'Solicitud #{solicitud_id} enviada a: {", ".join(destinatarios)}',
                solicitud_id,
                request.remote_addr
            )
            flash(f'✅ {message}', 'success')
        else:
            flash(f'❌ {message}', 'danger')
        
    except Exception as e:
        flash(f'Error al enviar correo: {str(e)}', 'danger')
    
    return redirect(url_for('solicitud_detalle', solicitud_id=solicitud_id))

@app.route('/email/test', methods=['POST'])
@login_required
@role_required('Administrador')
def email_test():
    """Enviar correo de prueba"""
    try:
        email_destino = request.form.get('email_destino')
        
        if not email_destino:
            flash('Debes proporcionar un email de destino', 'warning')
            return redirect(url_for('admin_usuarios'))
        
        success, message = EmailService.send_test_email(email_destino)
        
        if success:
            flash(f'✅ {message}', 'success')
        else:
            flash(f'❌ {message}', 'danger')
    
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('admin_usuarios'))

@app.route('/email/config-status')
@login_required
def email_config_status():
    """API para verificar estado de configuración de email"""
    is_configured = EmailService.is_configured()
    return jsonify({
        'configured': is_configured,
        'message': 'SMTP configurado correctamente' if is_configured else 'SMTP no configurado'
    })

