from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class Disco(models.Model):
    titulo = models.CharField(max_length=100)
    artista = models.CharField(max_length=100)
    genero = models.CharField(max_length=50)
    precio = models.DecimalField(max_digits=7, decimal_places=2)
    portada = models.ImageField(upload_to='portadas/', blank=True, null=True)
    spotify_id = models.CharField(max_length=100, blank=True, null=True)
    anio = models.IntegerField(blank=True, null=True)
    descripcion = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.titulo} - {self.artista}"

    def promedio_resenas(self):
        resenas = self.resena_set.all()
        if not resenas:
            return None
        return round(sum(r.estrellas for r in resenas) / len(resenas), 1)

    def total_rentas(self):
        return self.renta_set.count()


class Renta(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    disco = models.ForeignKey(Disco, on_delete=models.CASCADE)
    fecha_renta = models.DateTimeField(auto_now_add=True)
    metodo_pago = models.CharField(max_length=50, default="Tarjeta")
    dias_extra = models.IntegerField(default=0)

    def dias_restantes(self):
        duracion = 7 + self.dias_extra
        vencimiento = self.fecha_renta + timedelta(days=duracion)
        restante = vencimiento - timezone.now()
        dias = restante.days
        return dias if dias > 0 else 0

    def esta_activa(self):
        return self.dias_restantes() > 0

    def __str__(self):
        return f"{self.usuario.username} rentó {self.disco.titulo}"


class Favorito(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    disco = models.ForeignKey(Disco, on_delete=models.CASCADE)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('usuario', 'disco')

    def __str__(self):
        return f"{self.usuario.username} ♥ {self.disco.titulo}"


class Resena(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    disco = models.ForeignKey(Disco, on_delete=models.CASCADE)
    estrellas = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comentario = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('usuario', 'disco')

    def __str__(self):
        return f"{self.usuario.username} — {self.disco.titulo} ({self.estrellas}★)"
