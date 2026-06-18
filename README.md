# 🚚 Sinergia Logística — Sistema de Gestión de Pedidos Web

Plataforma web institucional + panel de seguimiento de pedidos para empresas de distribución. Centraliza la operación logística y le da a cada cliente visibilidad autónoma sobre sus pedidos, sin depender de llamadas o WhatsApp.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.0.6-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django%20REST%20Framework-3.15.2-A30000?logo=django&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3.3-7952B3?logo=bootstrap&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?logo=chart.js&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-dev-003B57?logo=sqlite&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-prod-4169E1?logo=postgresql&logoColor=white)
![Render](https://img.shields.io/badge/Deploy-Render.com-46E3B7?logo=render&logoColor=white)

---

## 📌 El problema

Muchas empresas logísticas de pequeño y mediano tamaño no tienen herramienta digital para informar el estado de los pedidos a sus clientes: todo se coordina por teléfono, WhatsApp o planillas manuales. Esto genera demoras, errores y falta de transparencia.

**Sinergia Logística** resuelve esto con un sitio institucional público + un panel privado por cliente, con métricas en tiempo real y reportes exportables con formato profesional.

## 🎬 Demo

> *(GIF / video del flujo: Home → Servicios → Login → Panel con KPIs, alertas, filtros y gráficos)*

## ✨ Funcionalidades principales

| Funcionalidad | Descripción |
|---|---|
| **Inicio de sesión por rol** | Administradores ven todos los pedidos; clientes solo los propios. |
| **KPI Cards** | Total de pedidos, monto total, pendientes y entregados, actualizados en vivo. |
| **Alerta de pedidos vencidos** | Aviso automático cuando la fecha de compromiso ya pasó sin entrega. |
| **Filtros dinámicos** | Por estado (Ingresado, Pendiente, Reprogramado, Cancelado, Entregado) y por mes. |
| **Tabla de pedidos con tooltips** | Detalle completo con ayudas contextuales en columnas técnicas. |
| **Gráfico de evolución mensual** | Línea con la cantidad de pedidos por mes. |
| **Gráfico de distribución por estado** | Donut con el porcentaje de pedidos en cada estado. |
| **Exportar a Excel** | Reporte `.xlsx` con colores de marca, glosario de estados y protección contra edición. |
| **Sitio público** | Home, Servicios, Quiénes somos y Contacto, con botón flotante de WhatsApp. |
| **Panel de administración Django** | Gestión de clientes, productos, planes y pedidos. |
| **Datos de prueba (seed)** | Comando que carga un entorno operativo simulado con múltiples clientes. |

## 🛠️ Tecnologías

| Capa | Tecnología |
|---|---|
| Lenguaje | Python / HTML / CSS / JavaScript |
| Backend | Django 5.0.6 |
| API REST | Django REST Framework 3.15.2 |
| Frontend | Bootstrap 5.3.3 + Chart.js |
| Base de datos | SQLite (desarrollo) / PostgreSQL (producción) |
| Servidor de producción | Gunicorn + Render.com |
| Archivos estáticos | WhiteNoise |
| Exportación de reportes | openpyxl 3.1.5 |
| Variables de entorno | python-decouple |
| Control de versiones | Git / GitHub |

## 🚀 Instalación local

```bash
# 1. Clonar el repo
git clone https://github.com/Romherre/sinergia.git
cd sinergia

# 2. Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux/Mac

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# (editar .env con tus valores)

# 5. Aplicar migraciones
python manage.py migrate

# 6. Crear superusuario
python manage.py createsuperuser

# 7. Correr el servidor
python manage.py runserver
```

Acceder en: http://127.0.0.1:8000

## 📁 Estructura del proyecto

```
sinergia/
├── core/               # Modelos, vistas API, admin
│   ├── models.py       # Cliente, Producto, PlanEnvio, Pedido, UserProfile
│   ├── views.py        # Panel + API REST + exportación Excel
│   └── admin.py        # Admin personalizado
├── public/             # Templates y archivos estáticos
│   ├── templates/      # HTML (base, home, panel, etc.)
│   └── static/css/     # Estilos
├── sinergia/           # Configuración del proyecto
│   ├── settings.py
│   └── urls.py
├── requirements.txt
├── build.sh            # Script de deploy para Render.com
└── manage.py
```

## ☁️ Deploy en Render.com

1. Crear cuenta en [render.com](https://render.com)
2. Nuevo → **Web Service** → conectar este repositorio
3. Configurar:
   - **Build Command:** `./build.sh`
   - **Start Command:** `gunicorn sinergia.wsgi`
4. Variables de entorno en Render:
   - `SECRET_KEY` = (clave segura generada)
   - `DEBUG` = `False`
   - `ALLOWED_HOSTS` = `tu-app.onrender.com`

## 📄 Documentación adicional

El detalle completo del relevamiento (problemática, alcance, investigación de mercado y beneficios esperados) está disponible en [`Propuesta-Proyecto-Sinergia-Herrera.docx`](./Propuesta-Proyecto-Sinergia-Herrera.docx), incluido en este repositorio.

## 👤 Desarrollado por

Proyecto freelance — **Romina Herrera** · [GitHub](https://github.com/Romherre)
