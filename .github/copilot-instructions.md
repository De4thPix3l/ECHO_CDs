# AI Copilot Instructions for ECHO CDs

## Project Overview
**ECHO CDs** is a Django-based CD rental marketplace. Users register, browse CDs by title/artist/genre, rent discs for 7-day periods, and manage their active rentals. The app uses MySQL (via HEIDIdb), Django's built-in auth, and a Spotify-inspired dark theme.

## Architecture & Key Flows

### 1. **Data Model** (`tienda/models.py`)
- **Disco**: Catalog items with `titulo`, `artista`, `genero` (choice field), `precio`, and `portada` image
- **Renta**: M2M between User and Disco, tracks rental date and calculates 7-day expiry via `dias_restantes()` method
- Foreign keys use `on_delete=models.CASCADE` — deleting a disc removes all its rentals

### 2. **URL Routing** (`core/urls.py`)
Core endpoints:
- `''` → `home` (search & browse)
- `register/` → custom user creation form
- `login/logout/` → Django's built-in auth views
- `rentar/<disco_id>/` → creates Renta record, redirect to home with success message
- `devolver/<renta_id>/` → soft-delete via `renta.delete()`, requires owner auth
- Media files served directly from `/media/` (portadas/)

### 3. **View Patterns** (`tienda/views.py`)
All authenticated views check `request.user.is_authenticated` before processing. Renting creates a Renta object atomically; returning is a direct delete. Search queries use `Q()` for OR filtering across multiple fields (case-insensitive).

### 4. **Database**
- **Engine**: MySQL (HEIDIdb) at `localhost:3306`
- **Name**: `echo_cds_db`
- **User**: `root` (no password in settings)
- **Note**: Settings has duplicate `STATIC_URL` and `MEDIA_URL` definitions — safe but redundant

## Key Conventions & Patterns

### Authentication & Permissions
- Use Django's `User` model directly (no custom profile)
- Auth enforcement: `if not request.user.is_authenticated: return redirect('login')`
- Never allow users to access/modify other users' rentals (use `usuario=request.user` in queries)

### Temporal Logic
- Rentals always expire 7 days after creation via `timedelta(days=7)`
- `dias_restantes()` returns string (e.g., "3 días"), max(0, dias) prevents negative values
- Timezone: Mexico City (`TIME_ZONE = 'America/Mexico_City'`)

### Messaging
Django messages framework with auto-dismiss (4s) on `home.html`. Use `messages.success()`, `messages.info()`, or `messages.error()` — template handles display styling (green background for Spotify theme).

### File Organization
- **Templates**: All in `templates/` root + `registration/` subdir (Django convention)
- **Media**: Uploaded images go to `media/portadas/` via `ImageField(upload_to='portadas/')`
- **Static**: CSS/JS in `static/css/` and similar
- **Spanish locale**: `LANGUAGE_CODE = 'es-mx'`

## Development Workflow

### Run the Server
```bash
python manage.py runserver
```
Runs on `http://localhost:8000`. Middleware stack includes CSRF, sessions, and auth.

### Database Operations
```bash
python manage.py migrate
python manage.py makemigrations tienda
```
Existing migrations: `0001_initial.py` (base schema), `0002_disco_genero.py` (genre field added).

### Admin Interface
```bash
python manage.py createsuperuser
# Visit http://localhost:8000/admin/
```
Register models in `tienda/admin.py` to expose them.

### Query Examples
```python
# Search (case-insensitive OR across fields)
Disco.objects.filter(Q(titulo__icontains=query) | Q(artista__icontains=query))

# User's rentals
Renta.objects.filter(usuario=request.user).order_by('-fecha_renta')

# Expiry check (in view)
dias = (renta.fecha_renta + timedelta(days=7) - timezone.now()).days
```

## Critical Details for Changes

1. **Adding model fields**: Always run `makemigrations` → create migration file → run `migrate`
2. **Auth-required views**: Wrap entry with `is_authenticated` check AND `get_object_or_404(..., usuario=request.user)` for ownership validation
3. **Form handling**: Use `UserCreationForm` for registration (built-in); POST methods always require `{% csrf_token %}`
4. **Rental logic**: Creation = instant Renta row; return = hard delete (no soft-delete flag exists)
5. **Image uploads**: Ensure `media/portadas/` exists and `MEDIA_ROOT` is writable

## File Reference Map
- **Core config**: [core/settings.py](core/settings.py#L1), [core/urls.py](core/urls.py#L1)
- **Models & logic**: [tienda/models.py](tienda/models.py#L1), [tienda/views.py](tienda/views.py#L1)
- **Templates**: [templates/home.html](templates/home.html#L1), [templates/mis_rentas.html](templates/mis_rentas.html#L1)
- **Auth forms**: [templates/registration/](templates/registration/)
