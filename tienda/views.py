from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.db.models import Q
from django.contrib import messages
from .models import Disco, Renta

def home(request):
    query = request.GET.get('q')
    if query:
        discos = Disco.objects.filter(
            Q(titulo__icontains=query) | 
            Q(artista__icontains=query) | 
            Q(genero__icontains=query)
        )
    else:
        discos = Disco.objects.all()
    return render(request, 'home.html', {'discos': discos, 'query': query})

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def rentar_disco(request, disco_id):
    if not request.user.is_authenticated:
        return redirect('login')
    disco = get_object_or_404(Disco, id=disco_id)
    nueva_renta = Renta.objects.create(usuario=request.user, disco=disco)
    messages.success(request, f"¡Éxito! Has rentado '{disco.titulo}'. Te quedan {nueva_renta.dias_restantes()}.")
    return redirect('home')

def mis_rentas(request):
    if not request.user.is_authenticated:
        return redirect('login')
    rentas = Renta.objects.filter(usuario=request.user).order_by('-fecha_renta')
    return render(request, 'mis_rentas.html', {'rentas': rentas})

# FUNCIÓN PARA BORRAR LA RENTA:
def devolver_disco(request, renta_id):
    if not request.user.is_authenticated:
        return redirect('login')
    # Solo permite borrar si la renta pertenece al usuario logueado
    renta = get_object_or_404(Renta, id=renta_id, usuario=request.user)
    titulo_disco = renta.disco.titulo
    renta.delete()
    messages.info(request, f"Has devuelto el disco '{titulo_disco}' correctamente.")
    return redirect('mis_rentas')