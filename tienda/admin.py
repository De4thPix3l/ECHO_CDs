from django.contrib import admin
from .models import Disco, Renta

@admin.register(Disco)
class DiscoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'artista', 'precio')

@admin.register(Renta)
class RentaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'disco', 'fecha_renta')