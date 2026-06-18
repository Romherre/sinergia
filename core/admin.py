from django.contrib import admin
from .models import Cliente, Producto, PlanEnvio, Pedido, UserProfile


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("razon_social", "cuit", "email", "telefono")
    search_fields = ("razon_social", "cuit", "email")


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "sku", "precio_unitario", "unidades_por_bulto")
    search_fields = ("nombre", "sku")


@admin.register(PlanEnvio)
class PlanEnvioAdmin(admin.ModelAdmin):
    list_display = ("nombre", "sla_descripcion")
    search_fields = ("nombre",)


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "cliente", "producto", "plan", "estado", "fecha_compromiso")
    search_fields = ("codigo", "cliente__razon_social", "producto__nombre", "producto__sku")
    list_filter = ("estado", "plan")
    autocomplete_fields = ("cliente", "producto", "plan")
    readonly_fields = (
        "codigo", "precio_unitario_snapshot", "cantidad_total_unidades",
        "monto_total", "fecha_creacion",
    )
    list_editable = ("estado",)

    @admin.action(description="Marcar como INGRESADO")
    def marcar_ingresado(self, request, qs):
        qs.update(estado="ingresado")

    @admin.action(description="Marcar como PENDIENTE")
    def marcar_pendiente(self, request, qs):
        qs.update(estado="pendiente")

    @admin.action(description="Marcar como REPROGRAMADO")
    def marcar_reprogramado(self, request, qs):
        qs.update(estado="reprogramado")

    @admin.action(description="Marcar como CANCELADO")
    def marcar_cancelado(self, request, qs):
        qs.update(estado="cancelado")

    @admin.action(description="Marcar como ENTREGADO")
    def marcar_entregado(self, request, qs):
        qs.update(estado="entregado")

    actions = [
        "marcar_ingresado", "marcar_pendiente", "marcar_reprogramado",
        "marcar_cancelado", "marcar_entregado",
    ]


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "cliente")
    list_filter = ("role",)
