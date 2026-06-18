from django.views.generic import TemplateView
from django.shortcuts import redirect


class ContactoView(TemplateView):
    template_name = "contacto.html"

    def post(self, request, *args, **kwargs):
        # Cuando el formulario es válido redirigimos con ?enviado=1
        # (aquí se podría agregar envío de email cuando haya backend configurado)
        return redirect("/contacto/?enviado=1")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["enviado"] = self.request.GET.get("enviado") == "1"
        return ctx
