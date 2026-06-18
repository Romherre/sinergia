"""
Agrega el cliente Champions S.A. con sus productos, usuario y pedidos demo.
No borra datos existentes.

Uso:
    python manage.py seed_champions
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from datetime import date, timedelta
from decimal import Decimal
from random import choice, randint, random

from core.models import Cliente, Producto, PlanEnvio, Pedido, UserProfile


AMBA_BOX = {
    "lat_min": -34.70, "lat_max": -34.50,
    "lng_min": -58.55, "lng_max": -58.35
}


def rand_coord():
    lat = AMBA_BOX["lat_min"] + (AMBA_BOX["lat_max"] - AMBA_BOX["lat_min"]) * random()
    lng = AMBA_BOX["lng_min"] + (AMBA_BOX["lng_max"] - AMBA_BOX["lng_min"]) * random()
    return Decimal(str(round(lat, 6))), Decimal(str(round(lng, 6)))


DIRECCIONES_AMBA = [
    "Av. Rivadavia 8540, Liniers",
    "Av. Cabildo 2150, Belgrano",
    "Av. San Martín 4300, Villa del Parque",
    "Av. Corrientes 5890, Villa Crespo",
    "Av. Mitre 2020, Avellaneda",
    "Av. Centenario 1100, San Justo",
    "Av. Calchaquí 3200, Quilmes",
    "Av. Hipólito Yrigoyen 5500, Lanús",
    "Av. Maipú 1800, Olivos",
    "Av. Gaona 3410, Ramos Mejía",
]


class Command(BaseCommand):
    help = "Seed del cliente Champions S.A. — agrega productos, usuario y pedidos demo"

    def handle(self, *args, **kwargs):

        # ── 1. Planes (reutiliza los existentes o los crea) ───────────────
        planes = []
        for nombre, sla in [
            ("Basico",   "Ventanas estándar"),
            ("Express",  "Corte 13:00 same-day"),
            ("Dedicado", "Rutas y SLA a medida"),
        ]:
            pl, _ = PlanEnvio.objects.update_or_create(
                nombre=nombre, defaults={"sla_descripcion": sla}
            )
            planes.append(pl)

        # ── 2. Productos específicos de Champions (artículos deportivos) ──
        prod_data = [
            ("Pelota de Fútbol Pro",   "CH-PELOTA-001", Decimal("8500"),  10),
            ("Camiseta Titular",       "CH-CAMIS-010",  Decimal("12000"), 12),
            ("Short Deportivo",        "CH-SHORT-020",  Decimal("7500"),  12),
            ("Botines Talle 42",       "CH-BOTIN-030",  Decimal("35000"),  1),
            ("Medias de Fútbol x3",    "CH-MEDIA-040",  Decimal("4500"),  24),
            ("Kit Entrenamiento Cono", "CH-KITEN-050",  Decimal("15000"),  5),
            ("Buzo Training",          "CH-BUZO-060",   Decimal("22000"),  6),
            ("Guantes de Arquero",     "CH-GUANT-070",  Decimal("18000"),  2),
        ]

        productos = []
        for nombre, sku, precio, bulto in prod_data:
            p, created = Producto.objects.update_or_create(
                sku=sku,
                defaults={
                    "nombre": nombre,
                    "precio_unitario": precio,
                    "unidades_por_bulto": bulto,
                }
            )
            productos.append(p)
            estado_txt = "creado" if created else "ya existía"
            self.stdout.write(f"  Producto {estado_txt}: {nombre}")

        # ── 3. Cliente Champions ──────────────────────────────────────────
        champions, created = Cliente.objects.get_or_create(
            razon_social="Champions S.A.",
            defaults={
                "cuit":     "30-99887766-5",
                "email":    "logistica@champions.example",
                "telefono": "+54 11 5500-2233",
                "direccion": "Av. del Deporte 1200, Lanús, Buenos Aires",
                "prefijo_codigo": "CH",
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS("  Cliente Champions S.A. creado"))
        else:
            self.stdout.write("  Cliente Champions S.A. ya existía")

        # ── 4. Usuario para Champions ─────────────────────────────────────
        u, user_created = User.objects.get_or_create(
            username="champions",
            defaults={
                "email": "ops@champions.example",
                "first_name": "Champions",
                "last_name": "S.A.",
            }
        )
        if user_created:
            u.set_password("champions123")
            u.save()
            self.stdout.write(self.style.SUCCESS(
                "  Usuario 'champions' creado  |  contraseña: champions123"
            ))
        else:
            self.stdout.write("  Usuario 'champions' ya existía — vinculando al cliente...")

        # Siempre vincula el usuario al cliente Champions (por si ya existía sin vincular)
        UserProfile.objects.update_or_create(
            user=u,
            defaults={"role": "cliente", "cliente": champions}
        )

        # ── 5. Pedidos de Champions ───────────────────────────────────────
        # Borrar solo los pedidos de Champions para poder re-ejecutar el seed
        borrados, _ = Pedido.objects.filter(cliente=champions).delete()
        self.stdout.write(f"  Pedidos anteriores de Champions eliminados: {borrados}")

        hoy = date.today()
        estados_peso = (
            ["ingresado"] * 3 +
            ["pendiente"] * 4 +
            ["reprogramado"] * 1 +
            ["cancelado"] * 1 +
            ["entregado"] * 6
        )  # más probabilidad de pendiente y entregado

        for i in range(30):
            prod = choice(productos)
            plan = choice(planes)
            tipo = choice(["unidad", "bulto"])
            cant = randint(1, 8)
            lat, lng = rand_coord()

            # Fechas distribuidas en los últimos 3 meses para que el gráfico se vea bien
            dias_atras = randint(0, 90)
            fecha_compromiso = hoy - timedelta(days=dias_atras)
            estado = choice(estados_peso)
            fecha_entrega_real = None
            if estado == "entregado":
                fecha_entrega_real = fecha_compromiso + timedelta(days=choice([0, 0, 1]))

            Pedido.objects.create(
                cliente=champions,
                producto=prod,
                plan=plan,
                tipo_cantidad=tipo,
                cantidad_enteros=cant,
                precio_unitario_snapshot=prod.precio_unitario,
                direccion_entrega=choice(DIRECCIONES_AMBA),
                lat=lat,
                lng=lng,
                fecha_compromiso=fecha_compromiso,
                fecha_entrega_real=fecha_entrega_real,
                estado=estado,
                notas="",
            )

        total = Pedido.objects.filter(cliente=champions).count()
        self.stdout.write(self.style.SUCCESS(
            f"\nSeed Champions completado -- {total} pedidos creados"
        ))
        self.stdout.write(
            "   Accedé con usuario: champions  /  contraseña: champions123"
        )
