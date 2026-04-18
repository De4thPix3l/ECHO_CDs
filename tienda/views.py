from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from .models import Disco, Renta, Favorito, Resena


# ──────────────────────────────────────────────
# HOME — con filtros, paginación y favoritos
# ──────────────────────────────────────────────
def home(request):
    discos = Disco.objects.all().prefetch_related('resena_set', 'renta_set')

    genero = request.GET.get('genero', '')
    orden = request.GET.get('orden', '')

    if genero:
        discos = discos.filter(genero__icontains=genero)

    if orden == 'precio_asc':
        discos = discos.order_by('precio')
    elif orden == 'precio_desc':
        discos = discos.order_by('-precio')
    elif orden == 'titulo':
        discos = discos.order_by('titulo')
    else:
        discos = discos.order_by('id')

    paginator = Paginator(discos, 12)
    page = request.GET.get('page', 1)
    discos_page = paginator.get_page(page)

    favoritos_ids = []
    if request.user.is_authenticated:
        favoritos_ids = list(
            Favorito.objects.filter(usuario=request.user).values_list('disco_id', flat=True)
        )

    # Rentas próximas a vencer (≤ 2 días) para notificación en navbar
    alertas = []
    if request.user.is_authenticated:
        rentas_activas = Renta.objects.filter(usuario=request.user)
        for r in rentas_activas:
            d = r.dias_restantes()
            if 0 < d <= 2:
                alertas.append(r)

    generos_disponibles = Disco.objects.values_list('genero', flat=True).distinct().order_by('genero')

    return render(request, 'home.html', {
        'discos': discos_page,
        'favoritos_ids': favoritos_ids,
        'alertas': alertas,
        'genero_sel': genero,
        'orden_sel': orden,
        'generos': generos_disponibles,
    })


# ──────────────────────────────────────────────
# BÚSQUEDA
# ──────────────────────────────────────────────
def buscar(request):
    query = request.GET.get('q')
    favoritos_ids = []
    if query:
        discos = Disco.objects.filter(
            Q(titulo__icontains=query) |
            Q(artista__icontains=query) |
            Q(genero__icontains=query)
        )
    else:
        discos = None
    if request.user.is_authenticated:
        favoritos_ids = list(
            Favorito.objects.filter(usuario=request.user).values_list('disco_id', flat=True)
        )
    return render(request, 'buscar.html', {
        'discos': discos,
        'query': query,
        'favoritos_ids': favoritos_ids,
    })


# ──────────────────────────────────────────────
# DETALLE DEL DISCO
# ──────────────────────────────────────────────
def detalle_disco(request, disco_id):
    disco = get_object_or_404(Disco, id=disco_id)
    resenas = Resena.objects.filter(disco=disco).order_by('-fecha')
    ya_rento = False
    es_favorito = False
    mi_resena = None

    if request.user.is_authenticated:
        ya_rento = Renta.objects.filter(usuario=request.user, disco=disco).exists()
        es_favorito = Favorito.objects.filter(usuario=request.user, disco=disco).exists()
        mi_resena = Resena.objects.filter(usuario=request.user, disco=disco).first()

    if request.method == 'POST' and request.user.is_authenticated:
        estrellas = int(request.POST.get('estrellas', 5))
        comentario = request.POST.get('comentario', '')
        Resena.objects.update_or_create(
            usuario=request.user,
            disco=disco,
            defaults={'estrellas': estrellas, 'comentario': comentario}
        )
        return redirect('detalle_disco', disco_id=disco_id)

    return render(request, 'detalle_disco.html', {
        'disco': disco,
        'resenas': resenas,
        'ya_rento': ya_rento,
        'es_favorito': es_favorito,
        'mi_resena': mi_resena,
        'rango_estrellas': range(1, 6),
    })


# ──────────────────────────────────────────────
# PAGO
# ──────────────────────────────────────────────
@login_required
def procesar_pago(request, disco_id):
    disco = get_object_or_404(Disco, id=disco_id)
    ya_activa = Renta.objects.filter(usuario=request.user, disco=disco).filter(
        fecha_renta__gte=timezone.now() - timedelta(days=7)
    ).first()

    if request.method == 'POST':
        metodo = request.POST.get('metodo_pago', 'Tarjeta')
        Renta.objects.create(usuario=request.user, disco=disco, metodo_pago=metodo)
        messages.success(request, f'¡Renta de "{disco.titulo}" completada!')
        return redirect('pago_exitoso', disco_id=disco_id)

    return render(request, 'pago.html', {
        'disco': disco,
        'ya_activa': ya_activa,
    })


@login_required
def pago_exitoso(request, disco_id):
    disco = get_object_or_404(Disco, id=disco_id)
    return render(request, 'pago_exitoso.html', {'disco': disco})


# ──────────────────────────────────────────────
# MIS RENTAS + RENOVAR
# ──────────────────────────────────────────────
@login_required
def mis_rentas(request):
    todas = Renta.objects.filter(usuario=request.user).order_by('-fecha_renta')
    activas = [r for r in todas if r.dias_restantes() > 0]
    vencidas = [r for r in todas if r.dias_restantes() == 0]
    return render(request, 'mis_rentas.html', {
        'activas': activas,
        'vencidas': vencidas,
    })


@login_required
def renovar_renta(request, renta_id):
    renta = get_object_or_404(Renta, id=renta_id, usuario=request.user)
    renta.dias_extra += 7
    renta.save()
    messages.success(request, f'"{renta.disco.titulo}" renovado por 7 días más.')
    return redirect('mis_rentas')


# ──────────────────────────────────────────────
# FAVORITOS (toggle AJAX + página)
# ──────────────────────────────────────────────
@login_required
def toggle_favorito(request, disco_id):
    disco = get_object_or_404(Disco, id=disco_id)
    fav, created = Favorito.objects.get_or_create(usuario=request.user, disco=disco)
    if not created:
        fav.delete()
        estado = False
    else:
        estado = True
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'favorito': estado})
    msg = f'"{disco.titulo}" agregado a favoritos.' if estado else f'"{disco.titulo}" eliminado de favoritos.'
    messages.success(request, msg)
    return redirect(request.META.get('HTTP_REFERER', 'home'))


@login_required
def mis_favoritos(request):
    favoritos = Favorito.objects.filter(usuario=request.user).select_related('disco').order_by('-fecha')
    return render(request, 'mis_favoritos.html', {'favoritos': favoritos})


# ──────────────────────────────────────────────
# DASHBOARD ADMIN
# ──────────────────────────────────────────────
def es_admin(user):
    return user.is_staff or user.is_superuser


@login_required
@user_passes_test(es_admin)
def dashboard_admin(request):
    from django.contrib.auth.models import User as DjUser
    total_rentas = Renta.objects.count()
    total_usuarios = DjUser.objects.filter(is_staff=False, is_superuser=False).count()
    total_discos = Disco.objects.count()
    ingresos = Renta.objects.aggregate(total=Sum('disco__precio'))['total'] or 0

    discos_top = (
        Disco.objects.annotate(num_rentas=Count('renta'))
        .order_by('-num_rentas')[:8]
    )

    rentas_recientes = Renta.objects.select_related('usuario', 'disco').order_by('-fecha_renta')[:15]

    activas_count = sum(1 for r in Renta.objects.all() if r.dias_restantes() > 0)
    vencidas_count = total_rentas - activas_count

    return render(request, 'dashboard_admin.html', {
        'total_rentas': total_rentas,
        'total_usuarios': total_usuarios,
        'total_discos': total_discos,
        'ingresos': ingresos,
        'discos_top': discos_top,
        'rentas_recientes': rentas_recientes,
        'activas_count': activas_count,
        'vencidas_count': vencidas_count,
    })


# ──────────────────────────────────────────────
# ADMIN — eliminar disco
# ──────────────────────────────────────────────
@login_required
def eliminar_disco(request, disco_id):
    if request.user.is_staff or request.user.is_superuser:
        disco = get_object_or_404(Disco, id=disco_id)
        disco.delete()
    return redirect('home')


# ──────────────────────────────────────────────
# AUTH
# ──────────────────────────────────────────────
def registro(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registro.html', {'form': form})


def login_personalizado(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_superuser or user.is_staff:
                return redirect('dashboard_admin')
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})
