# core/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import datetime, time, timedelta
from decimal import Decimal
import re

# ---- 1) Empresa / Cliente ----


# core/models.py
class Cliente(models.Model):
    razon_social = models.CharField(max_length=120, unique=True)
    cuit = models.CharField(max_length=20, blank=True)
    telefono = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    direccion = models.CharField(max_length=200, blank=True)

    # ← NUEVO (opcional): define el prefijo para códigos de pedido
    prefijo_codigo = models.CharField(max_length=5, blank=True, help_text="Ej: GL, URB, OL")

    def __str__(self):
        return f"{self.razon_social} ({self.cuit})" if self.cuit else self.razon_social


# ---- 2) Catálogos: Producto / Plan ----
class Producto(models.Model):
    nombre = models.CharField(max_length=80)
    sku = models.CharField(max_length=50, unique=True)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    unidades_por_bulto = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.nombre} ({self.sku})"


class PlanEnvio(models.Model):
    nombre = models.CharField(max_length=40)  # Básico | Express | Dedicado
    sla_descripcion = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.nombre


# ---- 3) Pedido ----
class Pedido(models.Model):
    ESTADOS = (
        ("ingresado", "Ingresado"),
        ("pendiente", "Pendiente"),
        ("reprogramado", "Reprogramado"),
        ("cancelado", "Cancelado"),
        ("entregado", "Entregado"),
    )

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    # ← importante: blank=True para que el admin no lo exija
    codigo = models.CharField(max_length=40, unique=True, blank=True)

    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    plan = models.ForeignKey(PlanEnvio, on_delete=models.PROTECT)

    tipo_cantidad = models.CharField(
        max_length=10,
        choices=(("unidad", "Unidad"), ("bulto", "Bulto")),
    )
    cantidad_enteros = models.PositiveIntegerField(default=1)

    # Calculados / snapshot
    precio_unitario_snapshot = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )
    cantidad_total_unidades = models.PositiveIntegerField(default=0)
    monto_total = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )

    direccion_entrega = models.CharField(max_length=200)
    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    fecha_creacion = models.DateTimeField(auto_now_add=True)
    # la completamos en save() para no pedirla en el admin
    fecha_compromiso = models.DateField(blank=True, null=True)
    fecha_entrega_real = models.DateField(null=True, blank=True)

    estado = models.CharField(max_length=12, choices=ESTADOS, default="ingresado")
    notas = models.TextField(blank=True)

    class Meta:
        ordering = ("-fecha_creacion",)

    # ---------- helpers para el código ----------
    def _cliente_prefijo(self) -> str:
        """
        Devuelve las siglas del cliente a partir de la razón social.
        'Glory Tech S.A.' -> 'GL'
        'ACME' -> 'AC'
        """
        nombre = (self.cliente.razon_social or "").upper()
        stop = {"SA", "S.A", "S.A.", "SRL", "S.R.L", "S.R.L.", "SAS", "S.A.S"}
        partes = [p for p in re.split(r"[\s,.\-]+", nombre) if p and p not in stop]
        if len(partes) >= 2:
            return partes[0][0] + partes[1][0]
        elif partes:
            return (partes[0] + "X")[:2]
        return "CL"

    def _generar_codigo_unico(self) -> str:
        """
        Genera: <PREFIJO_CLIENTE>-<SKU>-NNN   (si hay SKU)
                <PREFIJO_CLIENTE>-NNN         (si no hay SKU)
        Aumenta NNN hasta encontrar uno libre.
        """
        pref = self._cliente_prefijo()
        sku = (getattr(self.producto, "sku", "") or "").upper()
        base = f"{pref}-{sku}" if sku else pref

        # recolectar números ya usados para ese base
        usados = set()
        for c in Pedido.objects.filter(codigo__startswith=f"{base}-").values_list("codigo", flat=True):
            try:
                usados.add(int(c.split("-")[-1]))
            except Exception:
                pass

        n = 1
        while n in usados or Pedido.objects.filter(codigo=f"{base}-{n:03d}").exists():
            n += 1
        return f"{base}-{n:03d}"
    # --------------------------------------------

    # Regla de corte 13:00 (AMBA)
    def aplicar_regla_corte(self):
        ahora = timezone.localtime()
        corte = datetime.combine(ahora.date(), time(13, 0))
        self.fecha_compromiso = (
            ahora.date() if ahora <= corte else (ahora.date() + timedelta(days=1))
        )

    # Totales (considerando bulto)
    def recalcular_totales(self):
        unidades = self.cantidad_enteros or 0
        if self.tipo_cantidad == "bulto":
            unidades *= (self.producto.unidades_por_bulto or 1)
        self.cantidad_total_unidades = unidades

        pu = self.precio_unitario_snapshot or Decimal("0.00")
        self.monto_total = (Decimal(unidades) * Decimal(pu)).quantize(Decimal("0.01"))

    def save(self, *args, **kwargs):
        # Tomar snapshot del precio si no vino
        if not self.precio_unitario_snapshot and self.producto_id:
            self.precio_unitario_snapshot = self.producto.precio_unitario

        # Generar código si está vacío
        if not self.codigo and self.cliente_id:
            self.codigo = self._generar_codigo_unico()

        # Fecha compromiso automática si no viene seteada
        if not self.fecha_compromiso:
            if not self.pk and self.estado == "ingresado":
                self.aplicar_regla_corte()
            else:
                self.fecha_compromiso = timezone.localdate()

        # Calcular totales siempre antes de guardar
        self.recalcular_totales()

        super().save(*args, **kwargs)

    def __str__(self):
        return self.codigo

# ---- 4) Perfil de usuario (rol + cliente) ----
class UserProfile(models.Model):
    ROLE = (("admin", "Admin"), ("cliente", "Cliente"))
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    role = models.CharField(max_length=10, choices=ROLE, default="cliente")
    cliente = models.ForeignKey(Cliente, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"{self.user.username} ({self.role})"

