from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Disco(models.Model):
    GENEROS_CHOICES = [
        ('Rock', 'Rock'),
        ('Pop', 'Pop'),
        ('Metal', 'Metal'),
        ('Jazz', 'Jazz'),
        ('Reggaeton', 'Reggaeton'),
        ('Electronica', 'Electrónica'),
        ('Otros', 'Otros'),
    ]

    titulo = models.CharField(max_length=100)
    artista = models.CharField(max_length=100)
    genero = models.CharField(max_length=50, choices=GENEROS_CHOICES, default='Otros')
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    portada = models.ImageField(upload_to='portadas/')

    def __str__(self):
        return f"{self.titulo} - {self.artista} ({self.genero})"

class Renta(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    disco = models.ForeignKey(Disco, on_delete=models.CASCADE)
    fecha_renta = models.DateTimeField(auto_now_add=True)

    def dias_restantes(self):
        vencimiento = self.fecha_renta + timezone.timedelta(days=7)
        delta = vencimiento - timezone.now()
        dias = delta.days + 1
        return f"{max(0, dias)} días"
    
    dias_restantes.short_description = 'Días para vencimiento'

    def __str__(self):
        return f"{self.usuario.username} rentó {self.disco.titulo}"