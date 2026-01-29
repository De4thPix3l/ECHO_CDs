from django.contrib import admin
from .models import Disco, Renta

@admin.register(Disco)
class DiscoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'artista', 'genero', 'precio')
    list_filter = ('genero', 'artista')
    search_fields = ('titulo', 'artista')

@admin.register(Renta)
class RentaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'disco', 'fecha_renta', 'dias_restantes')
    list_filter = ('fecha_renta',)