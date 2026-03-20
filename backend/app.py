from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import os
import random

app = Flask(__name__)

# Configuración de CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Configuración de ruta dinámica para la base de datos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_DB = os.path.join(BASE_DIR, 'soporte.db')

# Constante de Presupuesto Inicial
PRESUPUESTO_IT_ANUAL = 1000000 

def conectar_db():
    """Establece conexión con la base de datos SQLite."""
    conn = sqlite3.connect(RUTA_DB)
    conn.row_factory = sqlite3.Row
    return conn

def inicializar_db():
    """Crea las tablas de persistencia para las nuevas mecánicas si no existen."""
    conn = conectar_db()
    cursor = conn.cursor()
    # Tabla para persistencia del presupuesto
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS configuracion (
            clave TEXT PRIMARY KEY,
            valor REAL
        )
    ''')
    # Tabla para feedback de tickets resueltos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tickets_completados (
            ticket_id TEXT PRIMARY KEY
        )
    ''')
    # Inicializar presupuesto si es la primera vez
    cursor.execute('SELECT valor FROM configuracion WHERE clave = "gasto_hardware"')
    if not cursor.fetchone():
        cursor.execute('INSERT INTO configuracion (clave, valor) VALUES ("gasto_hardware", 0)')
    
    conn.commit()
    conn.close()

# Inicializar mecánicas al arrancar
inicializar_db()


# ENDPOINTS DE AUTENTICACIÓN

@app.route('/api/login', methods=['POST'])
def login():
    datos = request.json
    usuario = datos.get('usuario')
    password = datos.get('password') 
    
    usuarios_registrados = {
        "admin": "admin123",
        "tecnico": "tecnico123"
    }

    if usuario in usuarios_registrados and usuarios_registrados[usuario] == password:
        return jsonify({
            "status": "success",
            "rol": "Administrador" if usuario == "admin" else "Tecnico",
            "mensaje": f"Bienvenido, {usuario}"
        }), 200
    
    return jsonify({
        "status": "error",
        "error": "Usuario o contraseña incorrectos"
    }), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    return jsonify({"status": "success", "mensaje": "Sesión cerrada"}), 200


# ENDPOINT: ESTADÍSTICAS GENERALES Y CARGA DE RED

@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        conn = conectar_db()
        cursor = conn.cursor()

        # MECÁNICA 3: Simulación de Carga de Red (Contexto IT)
        # Calculamos carga basada en tickets críticos de red
        cursor.execute('''
            SELECT COUNT(*) FROM tickets 
            WHERE "FiledAgainst" IN ('Systems', 'Access/Login') AND "Severity" IN ('3 - Major', '4 - Critical')
        ''')
        tickets_criticos_red = cursor.fetchone()[0]
        
        # Lógica de latencia simulada pero proporcional a la DB
        latencia = 15 + (tickets_criticos_red // 100) 
        estado_red = "Estable" if latencia < 50 else "Congestión Alta"

        metrics = {
            "datos_areas": 'SELECT "FiledAgainst", COUNT(*) as total FROM tickets GROUP BY "FiledAgainst"',
            "datos_prioridades": 'SELECT "Priority", COUNT(*) as total FROM tickets GROUP BY "Priority"',
            "datos_seniority": 'SELECT "RequestorSeniority", COUNT(*) as total FROM tickets GROUP BY "RequestorSeniority"',
            "datos_tipos": 'SELECT "TicketType", COUNT(*) as total FROM tickets GROUP BY "TicketType"',
            "datos_severidad": 'SELECT "Severity", COUNT(*) as total FROM tickets GROUP BY "Severity"'
        }
        
        resultados = {}
        for clave, query in metrics.items():
            cursor.execute(query)
            resultados[clave] = {row[0]: row[1] for row in cursor.fetchall()}

        # Inyectar datos de red
        resultados["infraestructura"] = {
            "latencia_ms": latencia,
            "estado": estado_red,
            "carga_servidores": min(100, (tickets_criticos_red // 50))
        }

        conn.close()
        return jsonify(resultados)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ENDPOINT: DASHBOARD ESTRATÉGICO (Administrador)

@app.route('/api/dashboard/admin', methods=['GET'])
def get_admin_dashboard():
    try:
        conn = conectar_db()
        cursor = conn.cursor()

        # 1. MECÁNICA: Persistencia del Presupuesto
        # Contamos tickets de hardware para actualizar el gasto persistente
        cursor.execute('SELECT COUNT(*) FROM tickets WHERE "TicketType" = \'Issue\' AND "FiledAgainst" = \'Hardware\'')
        tickets_hardware = cursor.fetchone()[0]
        gasto_calculado = tickets_hardware * 250 

        # Guardamos en la tabla de configuración para persistencia real
        cursor.execute('UPDATE configuracion SET valor = ? WHERE clave = "gasto_hardware"', (gasto_calculado,))
        conn.commit()

        # Recuperamos el valor (esto asegura que la lógica de persistencia funcione)
        cursor.execute('SELECT valor FROM configuracion WHERE clave = "gasto_hardware"')
        gasto_persistente = cursor.fetchone()['valor']

        cursor.execute('SELECT COUNT(*) as total FROM tickets')
        total_tickets = cursor.fetchone()['total']
        costo_total_estimado = total_tickets * 15
        
        porcentaje_presupuesto = (gasto_persistente / PRESUPUESTO_IT_ANUAL) * 100

        # 2. Gestión de SLA
        cursor.execute('''
            SELECT "FiledAgainst", 
            AVG(CASE WHEN "Priority" = '3 - High' THEN 4 ELSE 12 END) as avg_sla 
            FROM tickets GROUP BY "FiledAgainst"
        ''')
        sla_data = {row['FiledAgainst']: round(row['avg_sla'], 1) for row in cursor.fetchall()}

        # 3. Foco de Capacitación
        cursor.execute('''
            SELECT "FiledAgainst", COUNT(*) as total 
            FROM tickets 
            WHERE "RequestorSeniority" = '1 - Junior' 
            GROUP BY "FiledAgainst" 
            ORDER BY total DESC LIMIT 3
        ''')
        necesidad_capacitacion = {row['FiledAgainst']: row['total'] for row in cursor.fetchall()}

        conn.close()
        return jsonify({
            "status": "success",
            "presupuesto": {
                "total": PRESUPUESTO_IT_ANUAL,
                "gastado": gasto_persistente,
                "porcentaje": porcentaje_presupuesto,
                "alerta_obsolescencia": porcentaje_presupuesto > 80
            },
            "kpi_costo_operativo_total": costo_total_estimado,
            "sla_gestion": sla_data,
            "foco_capacitacion_junior": necesidad_capacitacion
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ENDPOINT: DASHBOARD OPERATIVO (Técnico)

@app.route('/api/dashboard/tecnico', methods=['GET'])
def get_tecnico_dashboard():
    try:
        conn = conectar_db()
        cursor = conn.cursor()

        # MECÁNICA 2: Feedback Visual de "Ticket Resuelto"
        # Seleccionamos tickets que NO estén en la tabla de completados
        cursor.execute('''
            SELECT "Ticket No" as id, "FiledAgainst", "Severity", "Priority" 
            FROM tickets 
            WHERE ("Priority" IN ('3 - High', '2 - Normal'))
            AND id NOT IN (SELECT ticket_id FROM tickets_completados)
            ORDER BY "Severity" DESC LIMIT 15
        ''')
        tickets_raw = [dict(row) for row in cursor.fetchall()]
        
        modelos_pc = ["Dell Latitude 5420", "HP EliteBook 840", "MacBook Pro M2", "Lenovo ThinkPad X1"]
        ruta_optima = []
        
        for t in tickets_raw:
            piso = random.randint(1, 4) 
            ruta_optima.append({
                "ticket_id": t['id'],
                "area": t['FiledAgainst'],
                "piso": f"Piso {piso}",
                "equipo_afectado": random.choice(modelos_pc) if t['FiledAgainst'] == 'Hardware' else "N/A",
                "prioridad": t['Priority']
            })
        
        ruta_optima.sort(key=lambda x: x['piso'])

        wiki_soluciones = {
            "Hardware": ["Verificar cables de poder", "Test de Memoria RAM", "Limpieza de ventiladores"],
            "Software": ["Reinstalar aplicación", "Borrar archivos temporales", "Actualizar Drivers"],
            "Access/Login": ["Resetear contraseña AD", "Sincronizar Azure ID", "Verificar MFA"],
            "Systems": ["Reiniciar servicio de impresión", "Check de conectividad VPN", "Revisar logs de servidor"]
        }

        # Mapa de Calor por Pisos
        cursor.execute('SELECT "FiledAgainst", COUNT(*) as total FROM tickets GROUP BY "FiledAgainst"')
        dept_stats = cursor.fetchall()
        mapa_pisos = {"Piso 1": 0, "Piso 2": 0, "Piso 3": 0, "Piso 4": 0}

        for row in dept_stats:
            d, c = row['FiledAgainst'], row['total']
            if d in ['Systems', 'Software']: mapa_pisos["Piso 3"] += c
            elif d in ['Management', 'Finance']: mapa_pisos["Piso 4"] += c
            elif d in ['HR', 'Legal']: mapa_pisos["Piso 2"] += c
            else: mapa_pisos["Piso 1"] += c

        conn.close()
        return jsonify({
            "status": "success",
            "ruta_desplazamiento": ruta_optima,
            "wiki": wiki_soluciones,
            "mapa_calor": mapa_pisos
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ENDPOINT ADICIONAL PARA LA MECÁNICA DE "RESOLVER TICKET"
@app.route('/api/resolver-ticket', methods=['POST'])
def resolver_ticket():
    """Registra un ticket como completado para que desaparezca de la ruta."""
    try:
        ticket_id = request.json.get('ticket_id')
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute('INSERT OR IGNORE INTO tickets_completados (ticket_id) VALUES (?)', (ticket_id,))
        conn.commit()
        conn.close()
        return jsonify({"status": "success", "mensaje": f"Ticket {ticket_id} resuelto"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# MECÁNICA: BOTÓN DE PÁNICO

@app.route('/api/panic-check', methods=['GET'])
def panic_check():
    try:
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as criticos FROM tickets WHERE "Severity" = \'4 - Critical\'')
        count = cursor.fetchone()['criticos']
        conn.close()
        return jsonify({"alerta": count > 5000, "total_criticos": count})
    except:
        return jsonify({"alerta": False})

if __name__ == '__main__':
    print("--------------------------------------------------")
    print("Servidor IT de Soporte Preventivo v2.0")
    print("Mecánicas: Presupuesto Persistente, Feedback Visual y Carga de Red")
    print("--------------------------------------------------")
    app.run(debug=True, host='0.0.0.0', port=5000)