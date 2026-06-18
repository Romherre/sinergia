from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views
from core.views import PanelView, ExportCSVView
from public.views import ContactoView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Páginas públicas
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    path('servicios/', TemplateView.as_view(template_name='servicios.html'), name='servicios'),
    path('quienes-somos/', TemplateView.as_view(template_name='quienes.html'), name='quienes'),
    path('contacto/', ContactoView.as_view(), name='contacto'),

    # Autenticación
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # Panel de cliente (vista protegida)
    path('panel/', PanelView.as_view(), name='panel'),

    # Descarga CSV directa desde el panel
    path('panel/exportar/', ExportCSVView.as_view(), name='exportar_csv'),

    # API interna
    path('api/', include('core.urls')),
]
