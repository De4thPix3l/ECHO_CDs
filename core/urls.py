from django.contrib import admin
from django.urls import path
from tienda import views
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('rentar/<int:disco_id>/', views.rentar_disco, name='rentar'),
    path('mis-rentas/', views.mis_rentas, name='mis_rentas'),
    
    # NUEVA RUTA PARA DEVOLVER:
    path('devolver/<int:renta_id>/', views.devolver_disco, name='devolver'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)