from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from random import choice, randint, random
from datetime import timedelta, date
from decimal import Decimal
from core.models import Producto, PlanEnvio, Pedido, Cliente, UserProfile

AMBA_BOX = { "lat_min": -34.70, "lat_max": -34.50, "lng_min": -58.55, "lng_max": -58.35 }

def rand_coord():
    lat = AMBA_BOX["lat_min"] + (AMBA_BOX["lat_max"]-AMBA_BOX["lat_min"]) * random()
    lng = AMBA_BOX["lng_min"] + (AMBA_BOX["lng_max"]-AMBA_BOX["lng_min"]) * random()
    return (Decimal(str(round(lat,6))), Decimal(str(round(lng,6))))

class Command(BaseCommand):
    help = "Seed multi-empresa: productos, planes, empresas, usuarios y pedidos"

    def handle(self, *args, **kwargs):
        # Productos Glory
        prod_data = [
            ("Soporte para compu","GL-SOP-001",20000,5),
            ("Aro de luz","GL-ARO-010",10000,10),
            ("Lámpara LED","GL-LED-020",2000,20),
        ]
        productos = []
        for n, sku, precio, bulto in prod_data:
            p,_ = Producto.objects.update_or_create(sku=sku, defaults={
                "nombre": n, "precio_unitario": precio, "unidades_por_bulto": bulto
            })
            productos.append(p)

        # Planes
        planes = []
        for nombre, sla in [
            ("Basico","Ventanas estándar"),
            ("Express","Corte 13:00 same-day"),
            ("Dedicado","Rutas y SLA a medida"),
        ]:
            pl,_ = PlanEnvio.objects.update_or_create(nombre=nombre, defaults={"sla_descripcion": sla})
            planes.append(pl)

        # Empresas (clientes) demo
        empresas = []
        clientes_data = [
            ("Glory Tech S.A.", "30-65432123-4", "compras@glory.example"),
            ("NeoSoft SRL", "30-88991234-5", "logistica@neosoft.example"),
            ("GreenMarket SA", "30-77112233-4", "ops@greenmarket.example"),
        ]
        for rz, cuit, mail in clientes_data:
            c,_ = Cliente.objects.get_or_create(razon_social=rz, defaults={
                "cuit": cuit, "email": mail, "telefono":"+54 11 4000-0000", "direccion":"AMBA"
            })
            empresas.append(c)

        # Usuarios admin y clientes
        if not User.objects.filter(username="admin").exists():
            admin = User.objects.create_user(username="admin", email="admin@sinergia.local")
            admin.set_password("admin123"); admin.save()
            UserProfile.objects.update_or_create(user=admin, defaults={"role":"admin", "cliente":None})
        # 1 usuario por empresa
        for c in empresas:
            uname = c.razon_social.split()[0].lower()
            if not User.objects.filter(username=uname).exists():
                u = User.objects.create_user(username=uname, email=f"ops@{uname}.example")
                u.set_password(f"{uname}123"); u.save()
                UserProfile.objects.update_or_create(user=u, defaults={"role":"cliente", "cliente":c})

        # Pedidos
        Pedido.objects.all().delete()
        hoy = date.today()
        estados = ["ingresado","pendiente","reprogramado","cancelado","entregado"]
        codigo_seq = 1000
        for c in empresas:
            for i in range(20):  # ~20 por empresa
                prod = choice(productos)
                plan = choice(planes)
                tipo = choice(["unidad","bulto"])
                cant = randint(1, 5)
                codigo = f"{c.razon_social.split()[0][:2].upper()}-{codigo_seq}"; codigo_seq += 1
                lat,lng = rand_coord()
                fecha_creacion = hoy - timedelta(days=randint(0, 29))
                estado = choice(estados)
                fecha_compromiso = fecha_creacion
                fecha_entrega_real = None
                if estado == "entregado":
                    fecha_entrega_real = fecha_creacion + timedelta(days=choice([0,0,1]))
                Pedido.objects.create(
                    cliente=c, codigo=codigo, producto=prod, plan=plan, tipo_cantidad=tipo,
                    cantidad_enteros=cant, precio_unitario_snapshot=prod.precio_unitario,
                    direccion_entrega="AMBA", lat=lat, lng=lng,
                    fecha_compromiso=fecha_compromiso, fecha_entrega_real=fecha_entrega_real,
                    estado=estado, notas=""
                )

        self.stdout.write(self.style.SUCCESS("Seed multi-empresa OK"))
