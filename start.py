#!/usr/bin/env python3
"""
Script de inicio para Railway
Maneja correctamente el puerto sin depender de expansión de shell
"""
import os
import sys
import time

def main():
    # Obtener puerto de Railway (o usar 5000 por defecto)
    port = os.environ.get('PORT', '5000')
    
    print(f"🚂 Starting on port: {port}")
    print(f"🔧 Environment: {os.environ.get('RAILWAY_ENVIRONMENT', 'development')}")
    
    # Verificar DATABASE_URL
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        # Ocultar contraseña en el log
        safe_url = database_url.split('@')[1] if '@' in database_url else 'configured'
        print(f"✅ DATABASE_URL is set: ...@{safe_url}")
    else:
        print("⚠️  WARNING: DATABASE_URL is not set!")
        print("   Please add PostgreSQL to your Railway project:")
        print("   Railway Dashboard → New → Database → Add PostgreSQL")
    
    # Inicializar base de datos si estamos en Railway
    if os.getenv('RAILWAY_ENVIRONMENT') and database_url:
        max_retries = 5
        retry_delay = 2
        
        for attempt in range(1, max_retries + 1):
            try:
                from database import init_database, seed_initial_data, get_db_connection
                print(f"🚂 Railway environment detected - checking database (attempt {attempt}/{max_retries})...")
                
                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public'")
                    count = cursor.fetchone()[0]
                    cursor.close()
                    conn.close()
                    
                    if count == 0:
                        print("📊 Database is empty, initializing...")
                        init_database()
                        seed_initial_data()
                        print("✅ Database initialized with default users")
                    else:
                        print(f"✅ Database already initialized ({count} tables)")
                    break  # Success, exit retry loop
                    
                except Exception as e:
                    if attempt < max_retries:
                        print(f"⚠️  Database check failed (attempt {attempt}/{max_retries}): {e}")
                        print(f"   Retrying in {retry_delay} seconds...")
                        time.sleep(retry_delay)
                        continue
                    else:
                        print(f"⚠️  Database check failed after {max_retries} attempts, attempting initialization: {e}")
                        try:
                            init_database()
                            seed_initial_data()
                            print("✅ Database initialized")
                        except Exception as init_error:
                            print(f"❌ Failed to initialize database: {init_error}")
                            print("   The app will start but database operations will fail.")
                            print("   Please ensure PostgreSQL is added to your Railway project.")
            except Exception as e:
                print(f"❌ Error during initialization (attempt {attempt}/{max_retries}): {e}")
                if attempt < max_retries:
                    print(f"   Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                else:
                    print("   Continuing anyway - app will start without database initialization")
    elif os.getenv('RAILWAY_ENVIRONMENT') and not database_url:
        print("⚠️  IMPORTANT: PostgreSQL is not configured!")
        print("   Add it in Railway Dashboard:")
        print("   1. Click 'New' in your project")
        print("   2. Select 'Database'")
        print("   3. Choose 'Add PostgreSQL'")
        print("   4. Railway will set DATABASE_URL automatically")
    
    # Iniciar Gunicorn con el puerto correcto
    print(f"🚀 Starting Gunicorn on 0.0.0.0:{port}")
    
    try:
        from gunicorn.app.base import BaseApplication
        
        class StandaloneApplication(BaseApplication):
            def __init__(self, app, options=None):
                self.options = options or {}
                self.application = app
                super().__init__()
            
            def load_config(self):
                for key, value in self.options.items():
                    if key in self.cfg.settings and value is not None:
                        self.cfg.set(key.lower(), value)
            
            def load(self):
                return self.application
        
        # Importar app
        from app import app
        
        # Configuración de Gunicorn
        options = {
            'bind': f'0.0.0.0:{port}',
            'workers': 2,
            'worker_class': 'sync',
            'timeout': 120,
            'preload_app': False,  # Cambiar a False para evitar problemas de importación
            'accesslog': '-',
            'errorlog': '-',
            'loglevel': 'info',
        }
        
        print("✅ Gunicorn configuration ready")
        StandaloneApplication(app, options).run()
        
    except Exception as e:
        print(f"❌ Failed to start Gunicorn: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()
