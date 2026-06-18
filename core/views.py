# core/views.py
import csv
import json
from decimal import Decimal

from django.http import HttpResponse
from django.utils import timezone
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Sum
from django.db.models.functions import ExtractMonth

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Pedido, Producto, PlanEnvio


# =========================
#         API REST
# =========================
class PedidoListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        qs = Pedido.objects.select_related("producto", "plan", "cliente").all()
        if hasattr(user, "profile") and user.profile.role == "cliente" and user.profile.cliente_id:
            qs = qs.filter(cliente_id=user.profile.cliente_id)

        data = [
            {
                "codigo": p.codigo,
                "producto": p.producto.nombre,
                "plan": p.plan.nombre,
                "cantidad": p.cantidad_total_unidades,
                "estado": p.estado,
                "fecha_compromiso": p.fecha_compromiso,
                "monto_total": float(p.monto_total or 0),
            }
            for p in qs
        ]
        return Response(data)


class ProductosView(APIView):
    def get(self, request):
        productos = Producto.objects.all().values("id", "nombre", "sku", "precio_unitario")
        return Response(list(productos))


class PlanesView(APIView):
    def get(self, request):
        planes = PlanEnvio.objects.all().values("id", "nombre", "sla_descripcion")
        return Response(list(planes))


class ExportCSVView(APIView):
    permission_classes = [IsAuthenticated]

    # Paleta de marca
    COLOR_VERDE      = "0F5132"   # navbar/footer
    COLOR_TEAL       = "0B6B5F"   # brand
    COLOR_TEAL_CLARO = "E6F2F0"   # fondo alternado filas
    COLOR_GRIS       = "F2F2F2"   # fondo filas pares
    COLOR_AMARILLO   = "FFF3CD"   # ingresado/pendiente
    COLOR_ROJO       = "F8D7DA"   # cancelado
    COLOR_AZUL       = "D1ECF1"   # reprogramado
    COLOR_EXITO      = "D4EDDA"   # entregado

    ESTADO_COLORES = {
        "ingresado":    ("555555", "E9ECEF"),
        "pendiente":    ("856404", "FFF3CD"),
        "reprogramado": ("0C5460", "D1ECF1"),
        "cancelado":    ("721C24", "F8D7DA"),
        "entregado":    ("155724", "D4EDDA"),
    }

    def get(self, request):
        import io
        from datetime import datetime
        from openpyxl import Workbook
        from openpyxl.styles import (PatternFill, Font, Alignment,
                                      Border, Side, GradientFill)
        from openpyxl.utils import get_column_letter

        user = request.user
        qs = Pedido.objects.select_related("producto", "plan", "cliente").all()

        if hasattr(user, "profile") and user.profile.role == "cliente" and user.profile.cliente_id:
            qs = qs.filter(cliente_id=user.profile.cliente_id)

        estado = request.GET.get("estado", "").strip()
        mes    = request.GET.get("mes", "").strip()
        if estado:
            qs = qs.filter(estado=estado)
        if mes.isdigit():
            qs = qs.filter(fecha_compromiso__month=int(mes))

        ahora = datetime.now()
        pedidos = list(qs.order_by("-fecha_compromiso"))

        # ── Helpers de estilo ─────────────────────────────────────────────
        def fill(hex_color):
            return PatternFill("solid", fgColor=hex_color)

        def thin_border():
            s = Side(style="thin", color="CCCCCC")
            return Border(left=s, right=s, top=s, bottom=s)

        def center(wrap=False):
            return Alignment(horizontal="center", vertical="center", wrap_text=wrap)

        def left(wrap=False):
            return Alignment(horizontal="left", vertical="center", wrap_text=wrap)

        # ── Workbook ──────────────────────────────────────────────────────
        wb = Workbook()
        ws = wb.active
        ws.title = "Pedidos"

        # ── Fila 1: título ────────────────────────────────────────────────
        ws.merge_cells("A1:I1")
        c = ws["A1"]
        c.value = "SINERGIA LOGISTICA  —  Reporte de Pedidos"
        c.font      = Font(name="Calibri", bold=True, size=14, color="FFFFFF")
        c.fill      = fill(self.COLOR_VERDE)
        c.alignment = center()
        ws.row_dimensions[1].height = 28

        # ── Fila 2: fecha y hora ──────────────────────────────────────────
        ws.merge_cells("A2:I2")
        c = ws["A2"]
        c.value = f"Generado el {ahora.strftime('%d/%m/%Y')} a las {ahora.strftime('%H:%M')} hs"
        c.font      = Font(name="Calibri", size=10, color="FFFFFF", italic=True)
        c.fill      = fill(self.COLOR_TEAL)
        c.alignment = center()
        ws.row_dimensions[2].height = 18

        # ── Fila 3: espacio ───────────────────────────────────────────────
        ws.row_dimensions[3].height = 8

        # ── Fila 4: aviso snapshot ────────────────────────────────────────
        ws.merge_cells("A4:I4")
        c = ws["A4"]
        c.value = ("AVISO: Este archivo es una fotografia del estado de sus pedidos al momento "
                   "de la descarga. Para ver el estado actualizado ingrese al panel online.")
        c.font      = Font(name="Calibri", size=9, color="856404", bold=True)
        c.fill      = fill("FFF3CD")
        c.alignment = left(wrap=True)
        ws.row_dimensions[4].height = 30

        # ── Filas 5-11: glosario de estados ──────────────────────────────
        glosario = [
            ("INGRESADO",    "555555", "E9ECEF",
             "Pedido recien registrado. Si supero el corte de las 13:00 hs, se procesa al dia siguiente."),
            ("PENDIENTE",    "856404", "FFF3CD",
             "En proceso / en distribucion. INGRESADO y PENDIENTE son pedidos que estan en camino."),
            ("ENTREGADO",    "155724", "D4EDDA",
             "Confirmado como recibido por el destinatario."),
            ("REPROGRAMADO", "0C5460", "D1ECF1",
             "Se reagendo por un inconveniente operativo."),
            ("CANCELADO",    "721C24", "F8D7DA",
             "El pedido fue cancelado."),
        ]

        ws.merge_cells("A5:I5")
        c = ws["A5"]
        c.value     = "Referencia de estados:"
        c.font      = Font(name="Calibri", size=9, bold=True, color="374151")
        c.fill      = fill("F3F4F6")
        c.alignment = left()
        ws.row_dimensions[5].height = 16

        for i, (nombre, txt_color, bg_color, desc) in enumerate(glosario, start=6):
            ws.merge_cells(f"A{i}:B{i}")
            badge = ws[f"A{i}"]
            badge.value     = nombre
            badge.font      = Font(name="Calibri", size=9, bold=True, color=txt_color)
            badge.fill      = fill(bg_color)
            badge.alignment = center()

            ws.merge_cells(f"C{i}:I{i}")
            desc_cell = ws[f"C{i}"]
            desc_cell.value     = desc
            desc_cell.font      = Font(name="Calibri", size=9, color="374151")
            desc_cell.fill      = fill("FAFAFA")
            desc_cell.alignment = left(wrap=True)
            ws.row_dimensions[i].height = 20

        # ── Fila 12: filtros (si los hay) ─────────────────────────────────
        fila_filtros = 12
        if estado or mes:
            meses_nombres = ["","Enero","Febrero","Marzo","Abril","Mayo","Junio",
                             "Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]
            partes = []
            if estado:
                partes.append(f"Estado: {estado.capitalize()}")
            if mes and mes.isdigit():
                partes.append(f"Mes: {meses_nombres[int(mes)]}")
            ws.merge_cells(f"A{fila_filtros}:I{fila_filtros}")
            c = ws[f"A{fila_filtros}"]
            c.value     = f"Filtros aplicados: {' | '.join(partes)}"
            c.font      = Font(name="Calibri", size=9, italic=True, color="374151")
            c.fill      = fill("EEF2FF")
            c.alignment = left()
            ws.row_dimensions[fila_filtros].height = 16
            fila_datos = fila_filtros + 2
        else:
            fila_datos = fila_filtros + 1

        # ── Encabezado de tabla ───────────────────────────────────────────
        columnas = ["Código", "Cliente", "Producto", "Plan", "Estado",
                    "Fecha Compromiso", "Precio Unitario", "Cant. Unidades", "Monto Total"]

        for col_idx, nombre in enumerate(columnas, start=1):
            c = ws.cell(row=fila_datos, column=col_idx, value=nombre)
            c.font      = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
            c.fill      = fill(self.COLOR_TEAL)
            c.alignment = center(wrap=True)
            c.border    = thin_border()
        ws.row_dimensions[fila_datos].height = 22

        # ── Filas de datos ────────────────────────────────────────────────
        for row_idx, p in enumerate(pedidos, start=fila_datos + 1):
            estado_p = p.estado
            _, bg = self.ESTADO_COLORES.get(estado_p, ("000000", "FFFFFF"))
            fila_bg = fill(bg) if row_idx % 2 == 0 else fill("FFFFFF")

            valores = [
                p.codigo,
                p.cliente.razon_social,
                p.producto.nombre,
                p.plan.nombre,
                p.get_estado_display(),
                p.fecha_compromiso.strftime("%d/%m/%Y") if p.fecha_compromiso else "",
                float(p.precio_unitario_snapshot) if p.precio_unitario_snapshot else 0,
                p.cantidad_total_unidades,
                float(p.monto_total) if p.monto_total else 0,
            ]

            for col_idx, valor in enumerate(valores, start=1):
                c = ws.cell(row=row_idx, column=col_idx, value=valor)
                c.font      = Font(name="Calibri", size=9)
                c.border    = thin_border()
                c.alignment = center() if col_idx in (1, 4, 5, 6, 7, 8, 9) else left()

                # Columna Estado: color según estado
                if col_idx == 5:
                    txt_c, bg_c = self.ESTADO_COLORES.get(estado_p, ("000000", "FFFFFF"))
                    c.fill = fill(bg_c)
                    c.font = Font(name="Calibri", size=9, bold=True, color=txt_c)
                else:
                    c.fill = fila_bg

                # Formato moneda
                if col_idx in (7, 9):
                    c.number_format = '"$"#,##0.00'

            ws.row_dimensions[row_idx].height = 16

        # ── Fila de total ─────────────────────────────────────────────────
        fila_total = fila_datos + len(pedidos) + 1
        ws.merge_cells(f"A{fila_total}:H{fila_total}")
        c = ws[f"A{fila_total}"]
        c.value     = f"Total de pedidos en este reporte: {len(pedidos)}"
        c.font      = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
        c.fill      = fill(self.COLOR_TEAL)
        c.alignment = left()

        # Suma de monto total
        col_monto = get_column_letter(9)
        inicio = fila_datos + 1
        fin    = fila_datos + len(pedidos)
        c2 = ws.cell(row=fila_total, column=9)
        c2.value         = f"=SUM({col_monto}{inicio}:{col_monto}{fin})"
        c2.font          = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
        c2.fill          = fill(self.COLOR_TEAL)
        c2.number_format = '"$"#,##0.00'
        c2.alignment     = center()

        # ── Anchos de columna ─────────────────────────────────────────────
        anchos = [14, 22, 22, 12, 14, 16, 15, 14, 14]
        for i, ancho in enumerate(anchos, start=1):
            ws.column_dimensions[get_column_letter(i)].width = ancho

        # ── Freeze encabezado ─────────────────────────────────────────────
        ws.freeze_panes = ws.cell(row=fila_datos + 1, column=1)

        # ── Protección: solo lectura, sin contraseña (cualquiera puede ver pero no editar) ──
        from openpyxl.worksheet.protection import SheetProtection
        ws.protection = SheetProtection(
            sheet=True,
            password="",          # sin contraseña = protección simbólica, fácil de quitar si hace falta
            selectLockedCells=False,
            selectUnlockedCells=False,
        )

        # ── Respuesta ─────────────────────────────────────────────────────
        nombre_archivo = f"pedidos_sinergia_{ahora.strftime('%Y%m%d_%H%M')}.xlsx"
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        response = HttpResponse(
            buffer.read(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        response["Content-Disposition"] = f'attachment; filename="{nombre_archivo}"'
        return response


class MetricasSeriesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"total_pedidos": Pedido.objects.count()})


# =========================
#         PANEL
# =========================
class PanelView(LoginRequiredMixin, TemplateView):
    template_name = "panel.html"

    MESES = [
        (1, "Enero"), (2, "Febrero"), (3, "Marzo"), (4, "Abril"),
        (5, "Mayo"), (6, "Junio"), (7, "Julio"), (8, "Agosto"),
        (9, "Septiembre"), (10, "Octubre"), (11, "Noviembre"), (12, "Diciembre"),
    ]
    MESES_CORTOS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
                    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        user = self.request.user
        qs_base = Pedido.objects.select_related("producto", "plan", "cliente").all()

        # Filtrar por cliente si es rol cliente
        cliente_actual = None
        if hasattr(user, "profile") and user.profile.cliente_id:
            cliente_actual = user.profile.cliente
            qs_base = qs_base.filter(cliente=cliente_actual)

        # --- Filtros por querystring ---
        estado_actual = (self.request.GET.get("estado") or "").strip()
        mes_actual = (self.request.GET.get("mes") or "").strip()

        qs = qs_base
        if estado_actual:
            qs = qs.filter(estado=estado_actual)
        if mes_actual.isdigit():
            qs = qs.filter(fecha_compromiso__month=int(mes_actual))

        pedidos = qs.order_by("-fecha_compromiso", "-fecha_creacion")
        total_pedidos = qs.count()

        # ── KPI cards ────────────────────────────────────────────────────────
        monto_total = qs.aggregate(t=Sum("monto_total"))["t"] or Decimal("0")
        pendientes = qs_base.filter(estado__in=["ingresado", "pendiente"]).count()
        entregados = qs_base.filter(estado="entregado").count()

        # ── Pedidos vencidos (alerta) ─────────────────────────────────────────
        hoy = timezone.now().date()
        vencidos = qs_base.filter(
            fecha_compromiso__lt=hoy,
            estado__in=["ingresado", "pendiente", "reprogramado"]
        ).count()

        # ── Gráfico de línea: pedidos por mes del año actual ──────────────────
        anio_actual = hoy.year
        qs_graf = qs_base
        if estado_actual:
            qs_graf = qs_graf.filter(estado=estado_actual)

        serie = (
            qs_graf.filter(fecha_compromiso__year=anio_actual)
                   .annotate(m=ExtractMonth("fecha_compromiso"))
                   .values("m")
                   .annotate(c=Count("id"))
                   .order_by("m")
        )
        conteos = {row["m"]: row["c"] for row in serie}
        chart_labels = self.MESES_CORTOS
        chart_data = [conteos.get(m, 0) for m in range(1, 13)]

        # ── Gráfico donut: distribución por estado ────────────────────────────
        estados_orden = ["ingresado", "pendiente", "reprogramado", "cancelado", "entregado"]
        estados_labels = ["Ingresado", "Pendiente", "Reprogramado", "Cancelado", "Entregado"]
        estados_colores = ["#6c757d", "#d97706", "#0891b2", "#374151", "#0b6b5f"]

        dist = (
            qs_base.values("estado")
                   .annotate(c=Count("id"))
        )
        dist_dict = {row["estado"]: row["c"] for row in dist}
        donut_data = [dist_dict.get(e, 0) for e in estados_orden]

        # --- Contexto final ---
        ctx.update({
            "today": hoy,
            "cliente_actual": cliente_actual,
            "pedidos": pedidos,
            "total_pedidos": total_pedidos,

            # KPI
            "monto_total": monto_total,
            "pendientes": pendientes,
            "entregados": entregados,
            "vencidos": vencidos,

            # filtros
            "estados": Pedido.ESTADOS,
            "estado_actual": estado_actual,
            "meses": self.MESES,
            "mes_actual": mes_actual,

            # gráfico línea
            "chart_labels_json": json.dumps(chart_labels, ensure_ascii=False),
            "chart_data_json": json.dumps(chart_data),

            # gráfico donut
            "donut_labels_json": json.dumps(estados_labels, ensure_ascii=False),
            "donut_data_json": json.dumps(donut_data),
            "donut_colores_json": json.dumps(estados_colores),
        })
        return ctx
