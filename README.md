# IT Infrastructure & Advanced Support Analytics
### Proyecto mitad de curso: Redes e Infraestructura 2026-03 

## 1. Fase de Definición

### 1.1. Identificación y Caracterización del Problema
En entornos corporativos de gran escala, la gestión de incidentes técnicos genera un volumen de datos masivo que a menudo no se traduce en decisiones estratégicas. El problema central es la dificultad para monitorear en tiempo real la salud de la infraestructura, el cumplimiento de los acuerdos de nivel de servicio (SLA) y la distribución eficiente de la carga de trabajo técnica. Esta solución aborda la necesidad de transformar registros estáticos en indicadores dinámicos de rendimiento.

### 1.2. Requerimientos de la Solución
* **Procesamiento Masivo:** Capacidad para gestionar y analizar un dataset de 50,000 registros de soporte técnico.
* **Arquitectura Descentralizada:** Implementación basada en microservicios independientes para Backend y Frontend.
* **Visualización Diferenciada:** Paneles de control específicos según el rol del usuario.
* **Persistencia de Datos:** Gestión de estados (presupuesto y tickets resueltos) mediante una base de datos relacional.
* **Simulación de Red:** Generación de métricas de latencia y carga de servidores basadas en el volumen de incidentes críticos.

### 1.3. Usuarios del Sistema y Comportamiento

#### Perfil: Administrador de IT (Estratégico)
* **Información presentada:** KPI de presupuesto anual de hardware, promedio de horas de SLA por departamento y detección de necesidades de capacitación para personal junior.
* **Comportamiento:** El administrador accede para evaluar la viabilidad financiera de la operación. Puede observar si el gasto en hardware supera el 80% del presupuesto para planificar renovaciones tecnológicas y monitorear qué áreas están excediendo los tiempos de respuesta permitidos.

#### Perfil: Técnico de Soporte (Operativo)
* **Información presentada:** Hoja de ruta optimizada por ubicación física (pisos), inventario de equipos afectados y acceso a una base de conocimientos (Wiki) de soluciones técnicas.
* **Comportamiento:** El técnico inicia sesión para visualizar su ruta de trabajo del día, organizada por prioridad y severidad. Al completar una tarea, marca el ticket como "Resuelto", lo que activa un feedback visual inmediato eliminando el registro de su lista activa y actualizando las estadísticas globales.

---

## 2. Fase de Diseño

### 2.1. Arquitectura de Microservicios
La solución se basa en una arquitectura de desacoplamiento total:
* **Backend (Microservicio de Lógica y Datos):** Desarrollado en **Python Flask**. Actúa como una API REST que procesa las consultas SQL y devuelve estructuras JSON. Gestiona la lógica de la "Mecánica de Pánico" y la persistencia del presupuesto.
* **Frontend (Microservicio de Interfaz):** Desarrollado en **HTML5, JavaScript (Vanilla ES6) y Bootstrap**. Se comunica con el backend mediante peticiones asíncronas (Fetch API). Se encarga de la renderización dinámica de gráficos mediante la librería **Chart.js**.

### 2.2. Modelo de Datos
Se implementó una base de datos **SQLite (`soporte.db`)** con el siguiente esquema:
* **`tickets`:** Tabla principal con 50,000 registros incluyendo campos como `Severity`, `Priority`, `FiledAgainst` y `RequestorSeniority`.
* **`configuracion`:** Almacenamiento clave-valor para la persistencia del gasto acumulado en hardware.
* **`tickets_completados`:** Tabla de relación que almacena los IDs de tickets finalizados para filtrar la vista operativa.

---

## 3. Fase de Implementación y Pruebas

### 3.1. Componentes del Sistema
* **Lógica de Negocio (`app.py`):** Implementación de endpoints RESTful con manejo de CORS para integración multiplataforma.
* **Procesamiento de Datos (`convertir_datos.py`):** Script para la migración y normalización del dataset CSV original a la estructura relacional.
* **Dashboard Dinámico:** Interfaz responsiva que adapta sus colores y funciones (Azul/Admin vs Verde/Técnico) según el token de sesión.

### 3.2. Pruebas de Integración y Cumplimiento
* **Prueba de Carga:** Verificación del tiempo de respuesta del backend ante consultas agregadas sobre los 50,000 registros.
* **Prueba de Flujo:** Validación de que la resolución de un ticket en el panel técnico impacta correctamente en los indicadores de presupuesto del panel administrador.
* **Prueba de Seguridad:** Validación del acceso restringido mediante el sistema de login por roles.

---

## 4. Fase de Despliegue

Para la puesta en marcha, se configuró un entorno de servidores dual:
* **Servidor Backend:** Ejecutado en el puerto **5000** bajo el dominio `api.danielbrand.it`.
* **Servidor Frontend:** Servido por **Apache (XAMPP)** en el puerto **80** bajo el dominio `soporte.danielbrand.it`.
* **Cliente de Acceso:** La aplicación es accesible desde un cliente Windows mediante la configuración del archivo `hosts` para la resolución de nombres de dominio locales.

---

## Estructura del Repositorio

```text
PROYECTO_SOPORTEPREVENTIVO/
├── backend/                # Microservicio de Lógica y Datos
│   ├── app.py              # Servidor Flask y API REST
│   ├── soporte.db          # Base de Datos SQLite
│   ├── convertir_datos.py  # Script de migración de datos
│   └── preparar_db.py      # Configuración inicial de tablas
├── frontend/               # Microservicio de Interfaz de Usuario
│   ├── index.html          # Página de acceso (Login)
│   └── dashboard.html      # Panel de control principal
└── README.md               # Documentación técnica




