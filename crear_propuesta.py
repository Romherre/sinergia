"""
Generador de Propuesta de Proyecto – Sinergia Logistica
Ejecutar: python crear_propuesta.py
Requiere: pip install python-docx
"""
import subprocess, sys

# Instala python-docx si no esta disponible
try:
    from docx import Document
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    from docx import Document

from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

# ── Paleta de colores ──────────────────────────────────────────────────────────
VERDE_OSCURO = RGBColor(0x0F, 0x51, 0x32)
TEAL         = RGBColor(0x0B, 0x6B, 0x5F)
GRIS_CLARO   = RGBColor(0xF2, 0xF2, 0xF2)
GRIS_MEDIO   = RGBColor(0xD9, 0xD9, 0xD9)
BLANCO       = RGBColor(0xFF, 0xFF, 0xFF)
NEGRO        = RGBColor(0x00, 0x00, 0x00)
ROJO_DA_VINCI = RGBColor(0xC0, 0x30, 0x30)

# ── Helpers ────────────────────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color: str):
    """Fondo de celda via XML directo."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def add_cell_borders(table):
    """Bordes finos en toda la tabla."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    for row in table.rows:
        for cell in row.cells:
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            tcBorders = OxmlElement('w:tcBorders')
            for side in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
                border_el = OxmlElement(f'w:{side}')
                border_el.set(qn('w:val'), 'single')
                border_el.set(qn('w:sz'), '4')
                border_el.set(qn('w:space'), '0')
                border_el.set(qn('w:color'), 'CCCCCC')
                tcBorders.append(border_el)
            tcPr.append(tcBorders)

def set_row_height(row, height_cm):
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    trHeight = OxmlElement('w:trHeight')
    trHeight.set(qn('w:val'), str(int(height_cm * 567)))
    trPr.append(trHeight)

def heading_run(para, text, size=12, bold=True, color=None, italic=False):
    run = para.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return run

def add_hr(doc):
    """Linea horizontal decorativa."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '0B6B5F')
    pBdr.append(bottom)
    pPr.append(pBdr)

def section_number(doc, number, title, top_space=18):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(top_space)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(f"{number}  {title.upper()}")
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = VERDE_OSCURO
    add_hr(doc)

def subsection(doc, number, title, top_space=12):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(top_space)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(f"  {number}  {title}")
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = TEAL

def body_text(doc, text, space_after=6):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    for run in p.runs:
        run.font.size = Pt(10)
    return p

def bold_label(doc, label, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run(label + " ")
    r1.bold = True
    r1.font.size = Pt(10)
    r2 = p.add_run(text)
    r2.font.size = Pt(10)
    return p

# ── Documento ──────────────────────────────────────────────────────────────────

doc = Document()

# Márgenes A4
section = doc.sections[0]
section.page_width  = Cm(21)
section.page_height = Cm(29.7)
section.left_margin   = Cm(2.5)
section.right_margin  = Cm(2.5)
section.top_margin    = Cm(2.5)
section.bottom_margin = Cm(2.5)

# Fuente por defecto
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(10)

# ── PORTADA ────────────────────────────────────────────────────────────────────

doc.add_paragraph()
doc.add_paragraph()

cover = doc.add_paragraph()
cover.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = cover.add_run("CARRERA: ANALISIS DE SISTEMAS\n")
r.bold = True; r.font.size = Pt(14); r.font.color.rgb = VERDE_OSCURO
r2 = cover.add_run("PROPUESTA DE PROYECTO – TRABAJO FINAL DE CARRERA\n\n")
r2.bold = True; r2.font.size = Pt(13)
r3 = cover.add_run("Sinergia Logistica\n")
r3.bold = True; r3.font.size = Pt(16); r3.font.color.rgb = TEAL
r4 = cover.add_run("Sistema de Gestion de Pedidos Web\n\n")
r4.font.size = Pt(11)
r5 = cover.add_run("Herrera Romina\n\n")
r5.font.size = Pt(12)

# Linea decorativa roja (como el PDF original)
cover_line = doc.add_paragraph()
cover_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
pPr = cover_line._p.get_or_add_pPr()
pBdr = OxmlElement('w:pBdr')
bottom = OxmlElement('w:bottom')
bottom.set(qn('w:val'), 'single')
bottom.set(qn('w:sz'), '12')
bottom.set(qn('w:space'), '1')
bottom.set(qn('w:color'), 'C03030')
pBdr.append(bottom)
pPr.append(pBdr)

doc.add_paragraph()
ver = doc.add_paragraph()
ver.alignment = WD_ALIGN_PARAGRAPH.RIGHT
rv = ver.add_run("Version 1")
rv.bold = True; rv.font.size = Pt(11)

doc.add_paragraph()
doc.add_paragraph()

footer_cover = doc.add_paragraph()
footer_cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
rf = footer_cover.add_run("Escuela Da Vinci – Analista de Sistemas")
rf.font.size = Pt(9); rf.font.color.rgb = RGBColor(0x80, 0x80, 0x80)

# ── SALTO DE PAGINA ────────────────────────────────────────────────────────────
doc.add_page_break()

# ── TABLA DE CONTENIDOS (manual) ───────────────────────────────────────────────
toc_title = doc.add_paragraph()
r = toc_title.add_run("Tabla de Contenidos")
r.bold = True; r.font.size = Pt(13)
toc_title.paragraph_format.space_after = Pt(10)

toc_items = [
    ("1", "INTRODUCCION", ""),
    ("1.1", "Objetivo del Documento", "3"),
    ("1.2", "Descripcion del equipo", "3"),
    ("2", "DESCRIPCION DEL PROYECTO", ""),
    ("2.1", "Nombre", "5"),
    ("2.2", "Alcance", "5"),
    ("2.3", "Tecnologia", "8"),
    ("2.4", "Necesidades a satisfacer / Oportunidad a ofrecer", "9"),
    ("2.5", "Beneficios esperados", "10"),
    ("2.6", "Investigacion de mercado", "11"),
]
for num, title, page in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    indent = Cm(1) if len(num) > 1 else Cm(0)
    p.paragraph_format.left_indent = indent
    rb = p.add_run(f"{num}  ")
    rb.bold = (len(num) == 1)
    rb.font.size = Pt(10)
    rt = p.add_run(title)
    rt.bold = (len(num) == 1)
    rt.font.size = Pt(10)
    if page:
        rp = p.add_run(f"  .....  {page}")
        rp.font.size = Pt(10)
        rp.font.color.rgb = RGBColor(0x80, 0x80, 0x80)

doc.add_page_break()

# ── 1. INTRODUCCION ────────────────────────────────────────────────────────────

section_number(doc, "1", "INTRODUCCION")

body_text(doc,
    "En la actualidad, muchas empresas del sector logístico de pequeño y mediano tamaño no "
    "cuentan con herramientas digitales para gestionar y comunicar el estado de sus pedidos a "
    "sus clientes. La coordinación se realiza mediante llamadas telefónicas, mensajes de "
    "WhatsApp o planillas de cálculo manuales, lo que genera demoras, errores y falta de "
    "transparencia en la operación."
)
body_text(doc,
    "A partir del análisis de esta problemática, se identificó la necesidad de desarrollar una "
    "solución web que centralice la información operativa y permita a los clientes hacer "
    "seguimiento de sus pedidos de forma autónoma, sin depender de la comunicación directa con "
    "el equipo logístico para cada consulta."
)
body_text(doc,
    "En este contexto surge Sinergia Logística: una plataforma web que integra un sitio "
    "institucional público con un panel de seguimiento privado por cliente, métricas operativas "
    "en tiempo real y exportación de reportes con formato institucional."
)

subsection(doc, "1.1", "Objetivo del Documento")
body_text(doc,
    "El objetivo del presente documento es describir la solución diseñada para abordar la "
    "problemática identificada en empresas logísticas de pequeño y mediano tamaño, detallando "
    "las funcionalidades del sistema desarrollado, las tecnologías empleadas y los beneficios "
    "esperados."
)
body_text(doc,
    "Este proyecto fue desarrollado de forma individual como trabajo de portfolio en el marco "
    "de la carrera Analista de Sistemas de la Escuela Da Vinci, con el objetivo de demostrar "
    "la aplicación integral de conocimientos en desarrollo web backend y frontend, diseño de "
    "interfaces, modelado de datos y despliegue de aplicaciones en producción."
)

subsection(doc, "1.2", "Descripcion del equipo")

bold_label(doc, "Integrante:", "Herrera Romina")

bold_label(doc, "Experiencia y conocimientos sobre la temática y la tecnología relacionada con el proyecto:", "")
body_text(doc,
    "Cuenta con conocimientos en desarrollo web, diseño UX/UI e investigación de usuarios (UX "
    "Research), aplicados al análisis de necesidades y al diseño de soluciones centradas en el "
    "usuario. Ha participado en el desarrollo de interfaces digitales, priorizando la "
    "organización de la información y la simplicidad de uso."
)
body_text(doc,
    "Para este proyecto desarrolló una aplicación web completa con Django: desde el modelado de "
    "la base de datos y la lógica de negocio en el backend, hasta el diseño del panel de cliente "
    "con Bootstrap y Chart.js, la exportación de reportes en Excel con openpyxl y el despliegue "
    "en Render.com."
)

bold_label(doc, "Necesidades requeridas de capacitación:", "")
body_text(doc,
    "Profundizar en testing automatizado para aplicaciones Django y ampliar conocimientos en "
    "despliegue de aplicaciones con pipelines de CI/CD."
)

doc.add_page_break()

# ── 2. DESCRIPCION DEL PROYECTO ────────────────────────────────────────────────

section_number(doc, "2", "DESCRIPCION DEL PROYECTO")

subsection(doc, "2.1", "Nombre")
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(10)
r = p.add_run("Sinergia Logistica  —  Sistema de Gestion de Pedidos Web")
r.bold = True; r.font.size = Pt(11)

subsection(doc, "2.2", "Alcance")

p_sub = doc.add_paragraph()
r_sub = p_sub.add_run("Funcionalidades de la aplicacion Web")
r_sub.bold = True; r_sub.underline = True; r_sub.font.size = Pt(10)
p_sub.paragraph_format.space_after = Pt(6)

# Tabla de funcionalidades
funcionalidades = [
    ("Nombre de la funcionalidad", "Descripcion de la funcionalidad", "Tipificacion\n(*ABM, reporte,\nlogica de negocio)", "Aplica a"),
    ("Inicio de sesion", "Autenticacion con usuario y contrasena. El sistema redirige segun el rol asignado (administrador o cliente).", "Logica de negocio", "Web"),
    ("Control de acceso por rol", "Los administradores visualizan pedidos de todos los clientes. Los usuarios tipo cliente ven exclusivamente sus propios pedidos.", "Logica de negocio", "Web"),
    ("Panel de pedidos", "Vista principal del cliente con tabla de pedidos, filtros por estado y mes, e indicadores de resumen al tope de la pagina.", "Reporte", "Web"),
    ("KPI Cards", "Tarjetas de metricas en el encabezado del panel: total de pedidos, monto total facturado, pedidos pendientes y pedidos entregados.", "Reporte", "Web"),
    ("Alerta de pedidos vencidos", "Banner de alerta automatico que indica la cantidad de pedidos cuya fecha de compromiso vencio y aun no fueron entregados.", "Logica de negocio", "Web"),
    ("Filtros de pedidos", "Permite filtrar la tabla por estado (Ingresado, Pendiente, Entregado, Reprogramado, Cancelado) y por mes del año.", "Logica de negocio", "Web"),
    ("Tabla de pedidos", "Listado detallado con codigo, producto, plan, estado, fecha de compromiso, precio unitario, unidades por bulto, cantidad total y monto total.", "Reporte", "Web"),
    ("Tooltips informativos", "Ayuda contextual en columnas de precio unitario, unidades por bulto y cantidad total, que explica el significado de cada campo.", "Logica de negocio", "Web"),
    ("Grafico de evolucion mensual", "Grafico de linea con la cantidad de pedidos registrados por mes en el periodo activo.", "Reporte", "Web"),
    ("Grafico de distribucion por estado", "Grafico donut con la distribucion porcentual de pedidos segun su estado, con colores diferenciados.", "Reporte", "Web"),
    ("Exportar a Excel", "Descarga de reporte .xlsx formateado con colores de marca, glosario de estados, advertencia de instantanea temporal y proteccion contra edicion.", "Reporte", "Web"),
    ("Sitio web publico", "Sitio institucional con paginas de Inicio, Servicios, Quienes Somos y Contacto.", "Lógica de negocio", "Web"),
    ("Formulario de contacto", "Formulario de consultas con validacion y mensaje de confirmacion de envio al usuario.", "ABM", "Web"),
    ("Boton WhatsApp flotante", "Acceso directo a WhatsApp mediante boton flotante visible en todas las paginas del sitio.", "Logica de negocio", "Web"),
    ("Panel de administracion Django", "Interfaz de administracion para gestionar clientes, productos, planes, pedidos y usuarios.", "ABM", "Web"),
    ("Datos de prueba (seed)", "Comando de gestion que carga datos de prueba con multiples clientes y productos, simulando un entorno operativo real.", "Logica de negocio", "Web"),
]

col_widths = [Cm(4.0), Cm(7.5), Cm(3.0), Cm(1.8)]
tbl = doc.add_table(rows=len(funcionalidades), cols=4)
tbl.style = 'Table Grid'

for row_idx, row_data in enumerate(funcionalidades):
    row = tbl.rows[row_idx]
    for col_idx, (cell_text, col_w) in enumerate(zip(row_data, col_widths)):
        cell = row.cells[col_idx]
        cell.width = col_w
        p = cell.paragraphs[0]
        run = p.add_run(cell_text)
        run.font.size = Pt(9)
        if row_idx == 0:
            run.bold = True
            set_cell_bg(cell, "0B6B5F")
            run.font.color.rgb = BLANCO
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            if row_idx % 2 == 0:
                set_cell_bg(cell, "F2F2F2")
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if col_idx == 1 else WD_ALIGN_PARAGRAPH.CENTER
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

add_cell_borders(tbl)

doc.add_page_break()

# 2.3 Tecnologia
subsection(doc, "2.3", "Tecnologia")

tecnologias = [
    ("Lenguaje de programacion", "Python / HTML / CSS / JavaScript"),
    ("Framework principal", "Django 5.0.6"),
    ("API REST", "Django REST Framework 3.15.2"),
    ("Frontend", "Bootstrap 5.3.3 + Chart.js"),
    ("Base de datos", "SQLite (desarrollo) / PostgreSQL (produccion)"),
    ("Sistema operativo", "Windows, macOS, Linux (navegador web)"),
    ("Servidor de produccion", "Gunicorn + Render.com"),
    ("Archivos estaticos", "WhiteNoise"),
    ("Exportacion de datos", "openpyxl 3.1.5"),
    ("Variables de entorno", "python-decouple"),
    ("Control de versiones", "Git / GitHub"),
]

tbl2 = doc.add_table(rows=len(tecnologias), cols=2)
tbl2.style = 'Table Grid'
for i, (campo, valor) in enumerate(tecnologias):
    row = tbl2.rows[i]
    c0 = row.cells[0]; c1 = row.cells[1]
    c0.width = Cm(5); c1.width = Cm(11.3)
    r0 = c0.paragraphs[0].add_run(campo)
    r0.bold = True; r0.font.size = Pt(9)
    r1 = c1.paragraphs[0].add_run(valor)
    r1.font.size = Pt(9)
    set_cell_bg(c0, "E6F2F0" if i % 2 == 0 else "F2F2F2")
    set_cell_bg(c1, "FFFFFF" if i % 2 == 0 else "FAFAFA")

add_cell_borders(tbl2)

doc.add_paragraph()

# 2.4 Necesidades
subsection(doc, "2.4", "Necesidades a satisfacer / Oportunidad a ofrecer")

body_text(doc,
    "El desarrollo de Sinergia Logística responde a necesidades concretas identificadas a partir "
    "del análisis del flujo operativo de empresas logísticas de pequeño y mediano tamaño."
)

necesidades = [
    ("Sin seguimiento digital de pedidos",
     "Los clientes llaman o envían mensajes de WhatsApp para consultar el estado de cada pedido. "
     "El equipo logístico invierte tiempo en responder consultas repetitivas que podrían resolverse "
     "de forma autónoma."),
    ("Falta de visibilidad operativa",
     "La empresa no cuenta con un tablero de métricas que muestre el estado general de las "
     "operaciones en tiempo real, dificultando la toma de decisiones y la detección temprana de problemas."),
    ("Sin reportes formales para clientes",
     "La información de pedidos se maneja en planillas internas que no se comparten con los clientes "
     "de forma estructurada ni con formato institucional."),
    ("Confusion en los estados de pedidos",
     "Los clientes no comprenden la diferencia entre los estados operativos (Ingresado, Pendiente, "
     "Reprogramado, etc.), generando consultas adicionales al equipo."),
    ("Pedidos vencidos sin visibilidad",
     "Los pedidos que superan su fecha de compromiso no son detectados a tiempo, "
     "afectando la satisfacción del cliente y la reputación operativa."),
    ("Sin presencia web institucional",
     "La empresa no tiene sitio web donde los clientes puedan conocer sus servicios o "
     "hacer consultas de forma autónoma."),
]

for titulo, descripcion in necesidades:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.5)
    r = p.add_run(titulo)
    r.bold = True; r.font.size = Pt(10); r.font.color.rgb = TEAL
    body_text_p = doc.add_paragraph(descripcion)
    body_text_p.paragraph_format.left_indent = Cm(0.5)
    body_text_p.paragraph_format.space_before = Pt(0)
    body_text_p.paragraph_format.space_after = Pt(6)
    for r in body_text_p.runs:
        r.font.size = Pt(10)

subsection(doc, "2.5", "Oportunidad a ofrecer")

body_text(doc,
    "El mercado de software logístico disponible ofrece principalmente dos tipos de soluciones: "
    "herramientas enterprise de alto costo orientadas a grandes flotas (TMS), y soluciones "
    "genéricas de gestión que no están diseñadas para el flujo logístico específico de una empresa "
    "distribuidora."
)
body_text(doc,
    "Sinergia Logística propone una solución liviana y orientada al cliente, que centraliza la "
    "información operativa en un portal web accesible sin necesidad de conocimientos técnicos. "
    "Permite a los clientes hacer seguimiento autónomo de sus pedidos, reduce la carga de consultas "
    "al equipo logístico y brinda a la empresa una visión de sus métricas operativas."
)
body_text(doc,
    "A diferencia de las soluciones genéricas, el sistema incorpora un glosario de estados dentro "
    "del panel, alertas automáticas de pedidos vencidos y reportes exportables con formato "
    "institucional, diseñados específicamente para comunicar información logística a clientes no "
    "técnicos."
)

doc.add_page_break()

# 2.6 Beneficios esperados
subsection(doc, "2.6", "Beneficios esperados", top_space=4)

body_text(doc, "Comparacion entre la situacion actual del usuario (sin Sinergia Logistica) y la situacion esperada post-implementacion:")

beneficios = [
    ("Items", "Situacion actual\n(sin Sinergia Logistica)", "Situacion post implementacion"),
    ("Seguimiento de pedidos",
     "El cliente llama o envia WhatsApp para consultar el estado de cada pedido.",
     "Panel web con estado actualizado, filtros por estado y mes, y alerta automatica de vencimientos."),
    ("Visibilidad de metricas",
     "Sin dashboard de resumen operativo. El equipo no tiene vision del total de pedidos ni montos.",
     "KPI cards con total de pedidos, monto total, pendientes y entregados actualizados en tiempo real."),
    ("Reportes para clientes",
     "Sin reportes formales. Los datos se manejan en planillas internas no compartidas.",
     "Excel descargable con formato de marca, glosario de estados y aviso de instantanea temporal."),
    ("Comprension de estados",
     "Confusion entre Ingresado, Pendiente y Reprogramado genera consultas adicionales al equipo.",
     "Tooltips explicativos en el panel y glosario incluido en el reporte Excel exportado."),
    ("Control de vencimientos",
     "Los pedidos vencidos pasan desapercibidos hasta que el cliente reclama por la demora.",
     "Alerta visual automatica con conteo de pedidos cuya fecha de compromiso ya vencio."),
    ("Presencia institucional",
     "Sin sitio web de referencia para clientes y nuevos contactos.",
     "Sitio publico con home, servicios, quienes somos, contacto y boton de WhatsApp flotante."),
]

col_w3 = [Cm(3.5), Cm(6.5), Cm(6.3)]
tbl3 = doc.add_table(rows=len(beneficios), cols=3)
tbl3.style = 'Table Grid'

for row_idx, row_data in enumerate(beneficios):
    row = tbl3.rows[row_idx]
    for col_idx, (txt, cw) in enumerate(zip(row_data, col_w3)):
        cell = row.cells[col_idx]
        cell.width = cw
        p = cell.paragraphs[0]
        run = p.add_run(txt)
        run.font.size = Pt(9)
        if row_idx == 0:
            run.bold = True
            set_cell_bg(cell, "374151")
            run.font.color.rgb = BLANCO
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            if col_idx == 0:
                run.bold = True
                set_cell_bg(cell, "E6F2F0")
            elif row_idx % 2 == 0:
                set_cell_bg(cell, "F9F9F9")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

add_cell_borders(tbl3)
doc.add_paragraph()

# 2.7 Investigacion de mercado
subsection(doc, "2.7", "Investigacion de mercado")

body_text(doc,
    "El mercado de software para gestion logistica ofrece diversas soluciones, desde herramientas "
    "enterprise de alto costo hasta plataformas genericas de gestion. Entre las mas representativas "
    "se encuentran TMS especializados, ERPs y soluciones informales como Excel y WhatsApp, que "
    "presentan limitaciones claras para el segmento de pequeñas y medianas empresas logísticas."
)
body_text(doc,
    "Sin embargo, ninguna de estas soluciones aborda de forma accesible y especifica la necesidad "
    "de un portal de seguimiento de pedidos orientado al cliente final de una empresa distribuidora. "
    "En este contexto, Sinergia Logistica se posiciona como una alternativa simple, accesible y "
    "centrada en la comunicacion entre la empresa logistica y sus clientes."
)

mercado = [
    ("Nombre de la aplicacion del mercado",
     "Funcionalidad de la aplicacion presente en el mercado",
     "Funcionalidad aplicacion propuesta",
     "Justificacion de las diferencias entre las funcionalidades"),
    ("Beetrack / SimpliRoute",
     "Tracking de entregas en tiempo real con GPS, optimizacion de rutas y notificaciones automaticas para flotas grandes.",
     "Portal de seguimiento web por cliente con panel de estados, metricas operativas y exportacion de reportes.",
     "Beetrack esta orientado a grandes flotas con dispositivos de campo. Sinergia Logistica se enfoca en visibilidad para el cliente B2B sin GPS ni equipamiento adicional."),
    ("SAP / ERP empresariales",
     "Suite integrada de gestion empresarial con modulos logisticos, financieros y de recursos humanos.",
     "Sistema enfocado en la gestion y comunicacion de pedidos, liviano y sin configuracion compleja.",
     "Los ERP requieren implementacion costosa y consultoria especializada. Sinergia Logistica puede desplegarse sin infraestructura adicional."),
    ("Excel + WhatsApp",
     "Registro manual de pedidos en planillas y comunicacion por mensajeria instantanea.",
     "Sistema centralizado con acceso web, estados en tiempo real y reportes descargables con formato institucional.",
     "Excel y WhatsApp no son sistemas: no permiten control de acceso por cliente, no generan alertas automaticas ni reportes con formato."),
    ("WooCommerce\n(plugins logisticos)",
     "Seguimiento de envios integrado con tienda online, orientado a comercio electronico B2C.",
     "Gestion de pedidos B2B logisticos con planes de distribucion, precios por cliente y metricas operativas.",
     "WooCommerce esta disenado para e-commerce minorista. No contempla la relacion cliente-operador logistico ni planes de distribucion personalizados."),
]

col_w4 = [Cm(3.0), Cm(4.5), Cm(4.5), Cm(4.3)]
tbl4 = doc.add_table(rows=len(mercado), cols=4)
tbl4.style = 'Table Grid'

for row_idx, row_data in enumerate(mercado):
    row = tbl4.rows[row_idx]
    for col_idx, (txt, cw) in enumerate(zip(row_data, col_w4)):
        cell = row.cells[col_idx]
        cell.width = cw
        p = cell.paragraphs[0]
        run = p.add_run(txt)
        run.font.size = Pt(8)
        if row_idx == 0:
            run.bold = True
            set_cell_bg(cell, "374151")
            run.font.color.rgb = BLANCO
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            if col_idx == 0:
                run.bold = True
                set_cell_bg(cell, "E6F2F0")
            elif row_idx % 2 == 0:
                set_cell_bg(cell, "F9F9F9")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

add_cell_borders(tbl4)
doc.add_paragraph()

body_text(doc,
    "En conclusion, Sinergia Logistica se posiciona como una alternativa clara, especifica y "
    "accesible frente a las soluciones existentes, cubriendo una necesidad real del mercado "
    "logistico de pequeñas y medianas empresas."
)

# ── PIE DE PAGINA ──────────────────────────────────────────────────────────────
from docx.oxml.ns import nsmap
from docx.opc.constants import RELATIONSHIP_TYPE as RT

section_obj = doc.sections[0]
footer = section_obj.footer
footer_p = footer.paragraphs[0]
footer_p.clear()
footer_p.paragraph_format.space_before = Pt(4)

pPr = footer_p._p.get_or_add_pPr()
pBdr = OxmlElement('w:pBdr')
top = OxmlElement('w:top')
top.set(qn('w:val'), 'single')
top.set(qn('w:sz'), '4')
top.set(qn('w:space'), '1')
top.set(qn('w:color'), 'CCCCCC')
pBdr.append(top)
pPr.append(pBdr)

r_foot1 = footer_p.add_run("Escuela Da Vinci - Analista de Sistemas")
r_foot1.font.size = Pt(8)
r_foot1.font.color.rgb = RGBColor(0x80, 0x80, 0x80)

from docx.oxml import OxmlElement as OE
r_tab = OE('w:r')
tab_el = OE('w:tab')
r_tab.append(tab_el)

from docx.oxml.ns import qn as qname
footer_p._p.append(r_tab)

tab_stops = OE('w:tabs')
ts = OE('w:tab')
ts.set(qname('w:val'), 'right')
ts.set(qname('w:pos'), '9360')
tab_stops.insert(0, ts)
pPr.append(tab_stops)

r_foot2 = footer_p.add_run("Propuesta de Proyecto - Version 1")
r_foot2.font.size = Pt(8)
r_foot2.font.color.rgb = RGBColor(0x80, 0x80, 0x80)

# ── GUARDAR ────────────────────────────────────────────────────────────────────
output_path = "Propuesta-Proyecto-Sinergia-Herrera.docx"
doc.save(output_path)
print(f"\n✓ Documento creado: {output_path}")
print("  Abrilo con Word o LibreOffice para verificarlo.\n")
