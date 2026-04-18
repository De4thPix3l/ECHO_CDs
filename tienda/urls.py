from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('buscar/', views.buscar, name='buscar'),
    path('disco/<int:disco_id>/', views.detalle_disco, name='detalle_disco'),
    path('eliminar/<int:disco_id>/', views.eliminar_disco, name='eliminar_disco'),
    path('pago/<int:disco_id>/', views.procesar_pago, name='procesar_pago'),
    path('pago/<int:disco_id>/exitoso/', views.pago_exitoso, name='pago_exitoso'),
    path('mis-rentas/', views.mis_rentas, name='mis_rentas'),
    path('mis-rentas/renovar/<int:renta_id>/', views.renovar_renta, name='renovar_renta'),
    path('favoritos/', views.mis_favoritos, name='mis_favoritos'),
    path('favoritos/toggle/<int:disco_id>/', views.toggle_favorito, name='toggle_favorito'),
    path('admin-dashboard/', views.dashboard_admin, name='dashboard_admin'),
    path('registro/', views.registro, name='registro'),
    path('login/', views.login_personalizado, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
